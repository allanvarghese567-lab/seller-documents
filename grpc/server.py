import os
import sys
from concurrent import futures

import grpc
import pandas as pd

import seller_documents_pb2 as pb
import seller_documents_pb2_grpc as pb_grpc

PARQUET = os.environ.get("PARQUET_PATH", "seller_documents_sale_deed_registration.parquet")
PORT = os.environ.get("PORT", "50051")


def load():
    # Read-only: the Parquet file is never modified.
    return pd.read_parquet(PARQUET)


def to_message(row):
    return pb.Document(
        id=int(row.id),
        category=row.category,
        document=row.document,
        applies_to=row.applies_to,
        original_required=bool(row.original_required),
        notes=row.notes,
    )


def filtered(df, request):
    if request.category:
        df = df[df.category == request.category]
    if request.original_only:
        df = df[df.original_required]
    return df


class Service(pb_grpc.SellerDocumentsServicer):
    def __init__(self):
        self.df = load()

    def ListDocuments(self, request, context):
        rows = filtered(self.df, request).itertuples()
        return pb.ListResponse(documents=[to_message(r) for r in rows])

    def StreamDocuments(self, request, context):
        for r in filtered(self.df, request).itertuples():
            yield to_message(r)


def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    pb_grpc.add_SellerDocumentsServicer_to_server(Service(), server)
    server.add_insecure_port(f"[::]:{PORT}")  # use TLS (add_secure_port) outside local testing
    server.start()
    print(f"gRPC server on :{PORT}", flush=True)
    server.wait_for_termination()


if __name__ == "__main__":
    serve()

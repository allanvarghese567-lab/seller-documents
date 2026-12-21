import os
import sys

import grpc

import seller_documents_pb2 as pb
import seller_documents_pb2_grpc as pb_grpc

TARGET = os.environ.get("TARGET", "localhost:50051")


def main():
    category = sys.argv[1] if len(sys.argv) > 1 else ""
    with grpc.insecure_channel(TARGET) as channel:
        stub = pb_grpc.SellerDocumentsStub(channel)
        request = pb.ListRequest(category=category, original_only=False)

        reply = stub.ListDocuments(request)
        print(f"ListDocuments: {len(reply.documents)} documents")

        print("StreamDocuments:")
        for d in stub.StreamDocuments(pb.ListRequest(category=category, original_only=True)):
            print(f"  [{d.id}] {d.document}")

        # size comparison for the same payload
        print("Protobuf bytes for the full list:", len(reply.SerializeToString()))


if __name__ == "__main__":
    main()

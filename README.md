# Seller documents for sale deed registration (India)

Documents usually needed from the seller under the Registration Act, 1908.
General guidance only, not legal advice. Rules vary by state.

## Contents

- data/seller_documents_sale_deed_registration.parquet: 21 rows (id, category, document, applies_to, original_required, notes)
- view/seller_documents_bilingual_view.html: English + Malayalam view (open in a browser). Malayalam is a working
  translation; have a native speaker check legal terms. The Parquet file is not modified.
- grpc/: Protobuf schema, Python gRPC server and client, generated stubs
- scripts/: make_parquet.py (builds the Parquet file), make_view.py (builds the HTML view from it)

## Setup

    pip install -r requirements.txt

## Run the gRPC service (HTTP/2)

    cd grpc
    PARQUET_PATH=../data/seller_documents_sale_deed_registration.parquet python server.py
    # in another terminal
    python client.py            # all categories
    python client.py Approvals  # one category

Regenerate stubs after editing the .proto:

    python -m grpc_tools.protoc -I. --python_out=. --grpc_python_out=. seller_documents.proto

## HTTP/3

Python gRPC does not support HTTP/3 (as of early 2026). grpc-dotnet is the stack with HTTP/3 support
(Kestrel, TLS required, QUIC/libmsquic on the host, UDP port open). Alternative: terminate HTTP/3 at a proxy
(Caddy, nginx) and talk HTTP/2 to this server. server.py uses an insecure port for local testing only; use TLS
(add_secure_port) in any real deployment.

## Rebuild

The scripts use absolute output paths from the build environment; edit the paths at the top/bottom of each
script before running.

    python scripts/make_parquet.py
    python scripts/make_view.py

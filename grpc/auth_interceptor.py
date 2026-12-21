"""
gRPC Server Interceptor – API Key + JWT authentication and usage metering.
"""
from __future__ import annotations
import logging
import os
from collections import defaultdict
from typing import Callable, Any

import grpc

logger = logging.getLogger("sellerdocs.auth")

_usage: dict[str, int] = defaultdict(int)

VALID_API_KEYS = set(
    k.strip()
    for k in os.environ.get("API_KEYS", "demo-key-kerala-2026,dev-key").split(",")
    if k.strip()
)

JWT_SECRET = os.environ.get("JWT_SECRET", "")


def _extract_metadata(context: grpc.ServicerContext) -> dict[str, str]:
    md = {}
    for key, value in context.invocation_metadata():
        md[key.lower()] = value
    return md


def _validate_api_key(md: dict[str, str]) -> str | None:
    key = md.get("x-api-key") or md.get("api-key")
    if key and key in VALID_API_KEYS:
        return key
    return None


def _validate_jwt(md: dict[str, str]) -> str | None:
    if not JWT_SECRET:
        return None
    token = md.get("authorization", "").removeprefix("Bearer ").strip()
    if not token:
        return None
    try:
        import jwt
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload.get("sub") or payload.get("tenant_id") or "jwt-user"
    except Exception as exc:
        logger.warning("JWT validation failed: %s", exc)
        return None


class AuthMeteringInterceptor(grpc.ServerInterceptor):
    """Requires valid x-api-key or Bearer JWT; meters per-tenant usage."""

    def intercept_service(self, continuation: Callable, handler_call_details: grpc.HandlerCallDetails) -> Any:
        def _wrapper(behavior, request_streaming, response_streaming):
            def new_behavior(request_or_iterator, context):
                md = _extract_metadata(context)
                tenant = _validate_api_key(md) or _validate_jwt(md)
                if not tenant:
                    context.abort(
                        grpc.StatusCode.UNAUTHENTICATED,
                        "Missing or invalid API key / JWT. Pass x-api-key or Authorization: Bearer <token>.",
                    )
                _usage[tenant] += 1
                logger.info("tenant=%s method=%s count=%s", tenant, handler_call_details.method, _usage[tenant])
                context.set_trailing_metadata((("x-tenant-id", tenant),))
                return behavior(request_or_iterator, context)
            return new_behavior

        handler = continuation(handler_call_details)
        if handler is None:
            return None
        if handler.unary_unary:
            return grpc.unary_unary_rpc_method_handler(
                _wrapper(handler.unary_unary, False, False),
                request_deserializer=handler.request_deserializer,
                response_serializer=handler.response_serializer,
            )
        if handler.unary_stream:
            return grpc.unary_stream_rpc_method_handler(
                _wrapper(handler.unary_stream, False, True),
                request_deserializer=handler.request_deserializer,
                response_serializer=handler.response_serializer,
            )
        return handler


def get_usage_snapshot() -> dict[str, int]:
    return dict(_usage)

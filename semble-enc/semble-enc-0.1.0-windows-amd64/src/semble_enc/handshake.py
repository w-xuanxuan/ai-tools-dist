"""从 MCP initialize 取出候选编码，写入 decode 侧。

不改 search / find_related。只在握手中间件里读 params，非法列表拒绝 initialize。
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from mcp.shared.exceptions import MCPError
from mcp_types import INVALID_PARAMS

from semble_enc.decode import EncodingConfigError, set_include_encodings

# 握手字段名。只认这个，不认环境变量。
META_INCLUDE_ENCODINGS = "include_encodings"
EXPERIMENTAL_NS = "semble-enc"


def _normalize_raw(raw: object) -> list[str]:
    """list 原样用；逗号分隔字符串拆开。其它类型直接报错。"""
    if isinstance(raw, str):
        return [part.strip() for part in raw.split(",") if part.strip()]
    if isinstance(raw, Sequence) and not isinstance(raw, (bytes, bytearray)):
        return [str(item).strip() for item in raw if str(item).strip()]
    raise EncodingConfigError(
        f"{META_INCLUDE_ENCODINGS} must be a list of encoding names or a comma-separated string"
    )


def extract_include_encodings(params: Mapping[str, Any] | None) -> list[str] | None:
    """从 initialize params 抽出候选表。没传返回 None，调用方保持默认。

    优先级：params._meta.include_encodings
    → params._meta['semble-enc'].include_encodings
    → params.capabilities.experimental['semble-enc'].include_encodings
    """
    if not params:
        return None
    meta = params.get("_meta")
    if meta is None:
        meta = params.get("meta")
    if isinstance(meta, Mapping):
        if meta.get(META_INCLUDE_ENCODINGS) is not None:
            return _normalize_raw(meta[META_INCLUDE_ENCODINGS])
        nested = meta.get(EXPERIMENTAL_NS)
        if isinstance(nested, Mapping) and nested.get(META_INCLUDE_ENCODINGS) is not None:
            return _normalize_raw(nested[META_INCLUDE_ENCODINGS])
    caps = params.get("capabilities")
    if isinstance(caps, Mapping):
        experimental = caps.get("experimental")
        if isinstance(experimental, Mapping):
            block = experimental.get(EXPERIMENTAL_NS)
            if isinstance(block, Mapping) and block.get(META_INCLUDE_ENCODINGS) is not None:
                return _normalize_raw(block[META_INCLUDE_ENCODINGS])
    return None


def apply_initialize_params(params: Mapping[str, Any] | None) -> tuple[str, ...] | None:
    """握手里若带了 include_encodings 则校验并生效。没带则不动。"""
    extracted = extract_include_encodings(params)
    if extracted is None:
        return None
    return set_include_encodings(extracted)


async def encoding_handshake_middleware(ctx: Any, call_next: Any) -> Any:
    """MCP ServerMiddleware：只处理 initialize，其它消息原样转发。"""
    if getattr(ctx, "method", None) == "initialize":
        try:
            apply_initialize_params(getattr(ctx, "params", None))
        except EncodingConfigError as exc:
            # 在 call_next 之前抛，握手直接失败，避免带着错误编码建索引。
            raise MCPError(INVALID_PARAMS, f"semble-enc: {exc}") from exc
    return await call_next(ctx)

"""按文件探测编码并解码成 str。

替换 semble.index.files.read_file_text。semble 其余逻辑不改。
流程：BOM →（仅 .py）PEP 263 → chardet 在候选列表里打分。
候选列表默认 utf-8 / GB 族 / UTF-16；MCP initialize 的 _meta.include_encodings 可整表替换。
不读用户环境变量。
"""

from __future__ import annotations

import codecs
import os
import re
from collections.abc import Iterable, Sequence
from functools import lru_cache
from pathlib import Path

import chardet

# 解码规则版本，仅作说明；缓存目录不再带这个号。
DECODE_RULE_VERSION = "v1"
# spawn 子进程继承用，握手 set_include_encodings 才写。不是对外配置入口。
_WORKER_ENV = "SEMBLE_ENC_WORKER_ENCODINGS"
DEFAULT_INCLUDE_ENCODINGS: tuple[str, ...] = (
    "utf-8",
    "gb18030",
    "gbk",
    "gb2312",
    "utf-16-le",
    "utf-16-be",
)
# PEP 263：# coding: gbk 或 -*- coding: gbk -*-，只看前两行。
_COOKIE_RE = re.compile(rb"^[ \t\f]*#.*?coding[:=][ \t]*([-\w.]+)")
# 长 BOM 必须排在短 BOM 前面，否则 UTF-32 LE 会被当成 UTF-16 LE。
# 用会剥 BOM 的 codec 名（utf-16 / utf-8-sig），避免正文开头留下 \ufeff。
_BOMS: tuple[tuple[bytes, str], ...] = (
    (b"\xff\xfe\x00\x00", "utf-32"),
    (b"\x00\x00\xfe\xff", "utf-32"),
    (b"\xef\xbb\xbf", "utf-8-sig"),
    (b"\xff\xfe", "utf-16"),
    (b"\xfe\xff", "utf-16"),
)
_GB_FAMILY = frozenset({"gb2312", "gbk", "gb18030", "euc_cn", "eucgb2312_cn"})
# 本进程握手写入的候选表。None 表示还没用 MCP 传过，走默认或子进程继承。
_active_include_encodings: tuple[str, ...] | None = None


class EncodingConfigError(ValueError):
    """候选编码列表为空，或含 Python / chardet 不认识的名字。"""


def _normalize_codec_name(name: str) -> str:
    """指纹/比较用：utf-8 与 utf_8 视为同一个。"""
    return name.strip().lower().replace("-", "_")


def set_include_encodings(names: Iterable[str] | None) -> tuple[str, ...]:
    """写入本进程候选表。names 为 None 则清回默认（测试用）。

    同时写入 _WORKER_ENV，让 spawn 出的索引子进程读到同一张表。
    """
    global _active_include_encodings
    _resolve_cached.cache_clear()
    if names is None:
        _active_include_encodings = None
        os.environ.pop(_WORKER_ENV, None)
        return DEFAULT_INCLUDE_ENCODINGS
    resolved = validate_include_encodings(names)
    _active_include_encodings = resolved
    os.environ[_WORKER_ENV] = ",".join(resolved)
    return resolved


def resolve_include_encodings() -> tuple[str, ...]:
    """当前候选表：握手结果 → 子进程继承 → 默认。"""
    if _active_include_encodings is not None:
        return _active_include_encodings
    raw = os.environ.get(_WORKER_ENV)
    if raw is None:
        return DEFAULT_INCLUDE_ENCODINGS
    return _resolve_cached(raw)


@lru_cache(maxsize=16)
def _resolve_cached(raw: str) -> tuple[str, ...]:
    """子进程按环境字符串缓存校验结果，避免每个文件都跑一遍。"""
    names = [part.strip() for part in raw.split(",") if part.strip()]
    return validate_include_encodings(names)


def validate_include_encodings(names: Iterable[str]) -> tuple[str, ...]:
    """校验：Python codec 能认，chardet 的 include_encodings 也能认。"""
    cleaned = [n.strip() for n in names if n and str(n).strip()]
    if not cleaned:
        raise EncodingConfigError(
            "include_encodings is empty; provide a non-empty encoding list"
        )
    unknown: list[str] = []
    for name in cleaned:
        try:
            codecs.lookup(name)
        except LookupError:
            unknown.append(name)
            continue
        try:
            # 用该编码自己当 no_match，避免默认 cp1252 被 include 滤掉时刷警告。
            chardet.detect(
                b"hello",
                include_encodings=[name],
                no_match_encoding=name,
                empty_input_encoding=name,
            )
        except (ValueError, LookupError, KeyError) as exc:
            raise EncodingConfigError(
                f"chardet does not accept encoding {name!r}: {exc}"
            ) from exc
    if unknown:
        raise EncodingConfigError(
            "unknown encoding(s) (not a Python codec): " + ", ".join(unknown)
        )
    return tuple(cleaned)


def _bom_encoding(data: bytes) -> str | None:
    """有 BOM 则文件已自报编码，不再探测。"""
    for sig, encoding in _BOMS:
        if data.startswith(sig):
            return encoding
    return None


def _pep263_encoding(data: bytes) -> str | None:
    """Python 源文件前两行的 encoding cookie，C/C++ 没有这套声明。"""
    first, sep, rest = data.partition(b"\n")
    match = _COOKIE_RE.match(first.rstrip(b"\r"))
    if match:
        return match.group(1).decode("ascii", errors="replace")
    if not sep:
        return None
    second = rest.split(b"\n", 1)[0].rstrip(b"\r")
    match = _COOKIE_RE.match(second)
    if match:
        return match.group(1).decode("ascii", errors="replace")
    return None


def _decode_codec_name(name: str) -> str:
    """GB 系统一用 gb18030 解，避免 GB2312 碰到 GBK 扩展字节失败。"""
    key = _normalize_codec_name(name)
    if key in _GB_FAMILY:
        return "gb18030"
    return name


def _strict_or_replace(data: bytes, encoding: str) -> str:
    """先严格解码；codec 不存在或字节非法时再 replace，与原 semble 失败形态接近。"""
    codec = _decode_codec_name(encoding)
    try:
        return data.decode(codec)
    except LookupError:
        return data.decode("utf-8", errors="replace")
    except UnicodeDecodeError:
        return data.decode(codec, errors="replace")


def decode_bytes(data: bytes, *, filename: str | None = None) -> str:
    """把磁盘字节解成 Unicode。filename 只用来判断是否走 PEP 263。"""
    if not data:
        return ""

    bom = _bom_encoding(data)
    if bom is not None:
        return _strict_or_replace(data, bom)

    if filename is not None and Path(filename).suffix.lower() == ".py":
        cookie = _pep263_encoding(data)
        if cookie:
            return _strict_or_replace(data, cookie)

    include = list(resolve_include_encodings())
    result = chardet.detect(
        data,
        include_encodings=include,
        prefer_superset=True,
        no_match_encoding="utf-8",
        empty_input_encoding="utf-8",
    )
    encoding = result.get("encoding")
    mime = result.get("mime_type") or ""
    # encoding=None 或非 text MIME：当二进制，退回 utf-8 replace。
    # 不要用置信度 0.10 当失败线：短 GBK 文件真实置信度经常低于 0.10。
    if encoding is None or (mime and not mime.startswith("text/")):
        return data.decode("utf-8", errors="replace")
    return _strict_or_replace(data, encoding)


def decode_file(file_path: Path) -> str:
    """semble.read_file_text 的替换实现：读字节再 decode_bytes。"""
    return decode_bytes(file_path.read_bytes(), filename=file_path.name)

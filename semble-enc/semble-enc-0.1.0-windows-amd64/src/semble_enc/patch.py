"""运行时补丁：只换 read_file_text，并隔开缓存 / 指向离线模型。

不改 MCP 工具、search、排序、分块、增量。create.py 用 from-import 绑了名字，
所以 files 和 create 里的 read_file_text 都要换。index.py 在 0.9 已不再引用，有则一并换。
MCP initialize 由 handshake 中间件读 include_encodings，不改工具签名。
"""

from __future__ import annotations

import os
from pathlib import Path

from semble_enc.decode import decode_file
from semble_enc.paths import append_enc_name, platform_cache_root, vendor_grammars_dir, vendor_model_dir, vendor_sparse_model_dir

_ENV_CACHE = "SEMBLE_CACHE_LOCATION"
_ENV_MODEL = "SEMBLE_MODEL_NAME"
_ENV_SPARSE = "SEMBLE_SPARSE_MODEL_NAME"
_ENV_GRAMMARS = "SEMBLE_GRAMMARS_CACHE_DIR"
# 同一解释器只补丁一次；.pth 与 __main__ 都会调用 apply。
_applied = False
_mcp_wrapped = False


class SembleIncompatibleError(RuntimeError):
    """当前 semble 没有预期的 read_file_text 绑定，不能静默降级。"""


def _dir_looks_like_model(path: Path) -> bool:
    """本地模型目录至少要有 config.json 或权重文件。"""
    return (path / "config.json").is_file() or (path / "model.safetensors").is_file()


def _configure_vendor_models() -> None:
    """有包内模型则写入 semble 已有的环境变量，并禁止再打 Hugging Face。"""
    dense = vendor_model_dir()
    if _dir_looks_like_model(dense):
        os.environ.setdefault(_ENV_MODEL, str(dense))
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    sparse = vendor_sparse_model_dir()
    if _dir_looks_like_model(sparse):
        os.environ.setdefault(_ENV_SPARSE, str(sparse))


def _configure_grammars() -> None:
    """grammar 解压到包内目录，避免写用户 ~/.cache 且离线可解压。"""
    grammars = vendor_grammars_dir()
    grammars.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault(_ENV_GRAMMARS, str(grammars))


def configure_cache_location() -> Path:
    """把 SEMBLE_CACHE_LOCATION 指到原路径名加 -enc 之后，不和原 semble 共用。

    用户已设自定义目录：最后一段后面加 -enc。
    未设：平台默认，应用名 semble → semble-enc。
    已是 -enc 路径则不再拼。
    """
    existing = os.environ.get(_ENV_CACHE)
    if existing:
        target = append_enc_name(Path(existing).expanduser())
    else:
        target = platform_cache_root()
    target.mkdir(parents=True, exist_ok=True)
    os.environ[_ENV_CACHE] = str(target)
    return target


def _bind(mod, original, label: str) -> None:
    """确认该模块的 read_file_text 仍是 files 里的原函数，再换成 decode_file。"""
    bound = getattr(mod, "read_file_text", None)
    if bound is None:
        raise SembleIncompatibleError(f"{label} has no read_file_text")
    if bound is not original:
        raise SembleIncompatibleError(
            f"{label}.read_file_text is not semble.index.files.read_file_text; "
            "semble-enc cannot patch this semble version"
        )
    mod.read_file_text = decode_file


def _patch_mcp_handshake() -> None:
    """给 semble.mcp.create_server 套上握手中间件。索引子进程没有 MCP 也无妨。"""
    global _mcp_wrapped
    if _mcp_wrapped:
        return
    try:
        import semble.mcp as mcp_mod
    except ImportError:
        return
    from semble_enc.handshake import encoding_handshake_middleware

    original = mcp_mod.create_server
    if getattr(original, "_semble_enc_wrapped", False):
        _mcp_wrapped = True
        return

    def wrapped(*args, **kwargs):
        server = original(*args, **kwargs)
        # 追加到链尾：不改工具，只在 initialize 上读 _meta。
        server.middleware.append(encoding_handshake_middleware)
        return server

    wrapped._semble_enc_wrapped = True  # type: ignore[attr-defined]
    mcp_mod.create_server = wrapped
    _mcp_wrapped = True


def apply() -> Path:
    """设置缓存与 vendor 环境变量，再替换 read_file_text。可重复调用。"""
    global _applied
    cache_dir = configure_cache_location()
    _configure_vendor_models()
    _configure_grammars()
    if _applied:
        return cache_dir

    import semble.index.create as create_mod
    import semble.index.files as files_mod
    import semble.index.index as index_mod

    original = files_mod.read_file_text
    if original is decode_file:
        # 例如 site 的 .pth 已经换过。
        _patch_mcp_handshake()
        _applied = True
        return cache_dir
    if getattr(original, "__module__", "") != "semble.index.files":
        raise SembleIncompatibleError(
            "semble.index.files.read_file_text is missing or already replaced; "
            f"got {original!r} from module {getattr(original, '__module__', None)!r}"
        )
    # create 用 from-import，必须改它自己的全局名，只改 files 模块不够。
    _bind(create_mod, original, "semble.index.create")
    files_mod.read_file_text = decode_file
    # 0.5 的 index.py 仍 from-import；0.9 已去掉，有才换。
    if getattr(index_mod, "read_file_text", None) is original:
        index_mod.read_file_text = decode_file
    _patch_mcp_handshake()
    _applied = True
    return cache_dir

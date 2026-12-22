"""路径解析：离线 vendor 目录和独立索引缓存根。

不改 semble 源码。模型/grammar 通过环境变量指到包内 vendor。
索引目录用原版 semble 路径的名字后面加间隔符再拼 enc（semble → semble-enc），不再分子目录。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# 解压包或开发树里 vendor/ 的覆盖入口，启动脚本会设成包根下的 vendor。
_ENV_VENDOR = "SEMBLE_ENC_VENDOR"
# 与 semble.cache 里的应用名对应，后面用 - 隔开再拼 enc。
_SEMBLE_CACHE_NAME = "semble"
_ENC_SUFFIX = "-enc"


def package_root() -> Path:
    """开发 checkout 或解压后的包根（含 pyproject.toml 与 vendor/）。"""
    here = Path(__file__).resolve()
    for parent in here.parents:
        # 源码树：pyproject + vendor 同时存在。
        if (parent / "pyproject.toml").is_file() and (parent / "vendor").is_dir():
            return parent
        # 解压包：不一定再走 hatch 布局，但 src/semble_enc 与 vendor 仍在一起。
        if (parent / "vendor").is_dir() and (parent / "src" / "semble_enc").is_dir():
            return parent
    # 安装到 site-packages 且无 vendor 时的兜底，通常会被 SEMBLE_ENC_VENDOR 覆盖。
    return here.parents[2]


def vendor_root() -> Path:
    """wheels / 模型 / grammar 缓存的根目录。"""
    override = os.environ.get(_ENV_VENDOR)
    if override:
        return Path(override).expanduser().resolve()
    return package_root() / "vendor"


def vendor_model_dir() -> Path:
    """稠密 embedding 模型目录，对应 SEMBLE_MODEL_NAME。"""
    dense = vendor_root() / "models" / "blink-code-16M-int8"
    if dense.is_dir():
        return dense
    # 兼容旧布局 vendor/model。
    return vendor_root() / "model"


def vendor_sparse_model_dir() -> Path:
    """稀疏模型目录，对应 SEMBLE_SPARSE_MODEL_NAME（semble 0.9+）。"""
    return vendor_root() / "models" / "shimmer"


def vendor_grammars_dir() -> Path:
    """semble-grammars 解压缓存，对应 SEMBLE_GRAMMARS_CACHE_DIR。"""
    return vendor_root() / "grammars"


def vendor_wheels_dir() -> Path:
    """离线 pip/uvx 用的 wheel 目录。"""
    return vendor_root() / "wheels"


def append_enc_name(path: Path) -> Path:
    """路径最后一段后面加 -enc；已经是 -enc 或 Windows 的 semble-enc/Cache 则原样返回。"""
    if path.parent.name == _SEMBLE_CACHE_NAME + _ENC_SUFFIX and path.name == "Cache":
        return path
    if path.name.endswith(_ENC_SUFFIX):
        return path
    return path.with_name(path.name + _ENC_SUFFIX)


def platform_cache_root() -> Path:
    """原版 semble 平台缓存目录，应用名从 semble 改成 semble-enc。"""
    name = _SEMBLE_CACHE_NAME + _ENC_SUFFIX
    if sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
        root = Path(base) if base else Path.home() / "AppData" / "Local"
        return root / name / "Cache"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Caches" / name
    xdg = os.environ.get("XDG_CACHE_HOME")
    return (Path(xdg) if xdg else Path.home() / ".cache") / name

"""命令行入口。

先 apply() 换掉 semble 的读文件函数、隔开缓存，再把进程交给 semble.cli.main。
之后所有子命令（search / find-related / MCP stdio）都是原版 semble。
"""

from __future__ import annotations

import sys

from semble_enc.decode import EncodingConfigError
from semble_enc.patch import SembleIncompatibleError, apply


def main() -> None:
    """包装入口：补丁失败则退出，成功则转调 semble。"""
    try:
        # 设置独立缓存、替换 read_file_text。编码表等 MCP initialize 再改。
        apply()
    except (EncodingConfigError, SembleIncompatibleError) as exc:
        print(f"semble-enc: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    # 推迟 import，保证 patch 已生效后再加载 CLI。
    from semble.cli import main as semble_main

    semble_main()


if __name__ == "__main__":
    main()

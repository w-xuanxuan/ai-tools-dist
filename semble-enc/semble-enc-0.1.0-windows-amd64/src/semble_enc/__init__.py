"""semble-enc 对外导出。

本包只包装 semble：不改 MCP 工具、检索、排序。外部若只要解码，用 decode_bytes / decode_file。
"""

from semble_enc.decode import DECODE_RULE_VERSION, decode_bytes, decode_file

__all__ = ["DECODE_RULE_VERSION", "decode_bytes", "decode_file"]

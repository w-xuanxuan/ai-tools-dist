# semble-enc

**只做包装，不改写 semble。** 原样启动 `semble` 的 CLI / MCP，读源码和忽略规则时做编码探测。GBK / UTF-8 / UTF-16 源码里的中文因此能进索引。

和 [csrcidx](../csrcidx/README.md) 不同：csrcidx 是自研检索工具。精确符号、正则、日志字符串仍用 csrcidx。

下文标记：

- **原版**：`semble` 自带，本项目不改行为
- **本项目**：包装器加上的入口、探测、缓存、发布包

## 1. 部署（下载即可用）**【本项目】**

本项目没有、也不生成 exe/二进制。默认发布 **slim** 包：源码 + 模型。Python 依赖不进包，首次运行由 `uvx` 从本机已配置的 **内部镜像** 下载。完全访问不到索引时，再用 `offline` 包。当前公开仓只提供 slim。

下载 [`semble-enc-0.1.0-windows-amd64.zip`](semble-enc-0.1.0-windows-amd64.zip)，解压到固定位置，例如 `C:\tools\semble-enc\`。不要只拷 `src/`。

### 1.1 slim 和 offline

| | slim（默认） | offline |
|---|---|---|
| 目录里有什么 | 源码、模型、启动脚本、README | slim 全部内容 + `vendor/wheels/` |
| 大约体积 | 一百兆出头（代码模型 + 多语言模型） | 再加约 180MB 本系统 wheel |
| 首次运行要什么网 | 能访问内部 PyPI/uv 镜像 | 不访问索引 |
| 模型从哪来 | 包内 `vendor/models/`，不访问 Hugging Face | 同左 |
| 启动 | `uvx --from <目录> semble-enc` | `uvx --offline --no-index --from <目录> --find-links <目录>\vendor\wheels semble-enc` |
| 何时用 | 内网已有内部镜像 | 机器完全不能拉包 |

内部镜像地址不写进包。沿用这台机器上 uv / pip 已经配好的 index（例如 `UV_INDEX_URL`、`pip.ini`、公司统一的 uv 配置）。`uvx` 会按 `pyproject.toml` 安装 `semble[mcp]`、`chardet` 及其依赖。

### 1.2 slim 目录内容

```text
C:\tools\semble-enc\
  pyproject.toml              包装器项目定义，uvx --from 读这里
  src\semble_enc\             包装器源码
  src\semble_enc.pth          子进程也走编码探测
  vendor\models\
    blink-code-16M-int8\      默认稠密模型，搜代码
    shimmer\                  默认稀疏模型，搜代码
    blink-multilingual-64M-int8\  多语言稠密模型，搜中文文档
    shimmer-multilingual\     多语言稀疏模型，搜中文文档
  vendor\grammars\            空目录；首次运行解压 tree-sitter grammar
  semble-enc.ps1              代填环境变量再调 uvx
  README.md                   使用说明
```

slim **没有** `vendor\wheels\`。看到这个目录且里面有 `.whl`，说明拿到的是 offline 包。

### 1.3 安装与启动

1. 本机安装 [uv](https://docs.astral.sh/uv/)（有 `uvx` 即可）。包内不带 Python。
2. 确认这台机器能从内部镜像装包。
3. 启动（PowerShell）。推荐直接跑包装脚本，它会设好模型路径：

```powershell
C:\tools\semble-enc\semble-enc.ps1 search D:\src\some-repo "初始化失败"
```

不带子命令则进入 MCP stdio：

```powershell
C:\tools\semble-enc\semble-enc.ps1
```

手写 uvx 时必须自己带环境变量，否则找不到包内模型：

```powershell
$Root = "C:\tools\semble-enc"
$env:SEMBLE_ENC_VENDOR = "$Root\vendor"
$env:SEMBLE_MODEL_NAME = "$Root\vendor\models\blink-code-16M-int8"
$env:SEMBLE_SPARSE_MODEL_NAME = "$Root\vendor\models\shimmer"
$env:SEMBLE_GRAMMARS_CACHE_DIR = "$Root\vendor\grammars"
$env:HF_HUB_OFFLINE = "1"
uvx --from $Root semble-enc search D:\src\some-repo "初始化失败"
```

`semble-enc.ps1` 会检查 `vendor\wheels\*.whl`：有则走 offline 参数，没有则 `uvx --from $Root semble-enc`，让 uvx 去内部镜像拉依赖。

首次运行会下载依赖，之后走 uv 缓存。模型始终读包内文件。

当前公开仓只提供 Windows amd64 slim 包。

## 2. 使用说明

启动用 **本项目** 的 `uvx --from <安装目录> ... semble-enc`，或直接跑 `semble-enc.ps1`。进去之后的子命令、参数、MCP 工具都是 **原版**。CLI 同样要带第 1 节的环境变量，否则找不到包内模型。

### 2.1 CLI **【原版子命令，本项目入口】**

```powershell
# Windows slim。包装脚本会带上模型路径；手写 uvx 时先设第 1.3 节环境变量。
C:\tools\semble-enc\semble-enc.ps1 search D:\src\some-repo "初始化失败"
C:\tools\semble-enc\semble-enc.ps1 find-related D:\src\some-repo src\sensor.c 12
C:\tools\semble-enc\semble-enc.ps1 clear index
```

| 命令 | 归属 | 作用 |
|---|---|---|
| `search <query> [path...]` | 原版 | 自然语言 / 代码意图检索。`-k`、`--max-snippet-lines`、`--content`、`--format` 同原版 |
| `find-related <file> <line> [path...]` | 原版 | 按已有位置找相似代码 |
| `file-types` | 原版 | 列出各 content 类型会索引的扩展名 |
| `clear all\|index\|savings\|orphans` | 原版 | 清缓存。实际清的是 **本项目** 的 `-enc` 目录，不动原版 `semble` 缓存 |
| `savings` | 原版 | token 节省统计 |
| `install` / `uninstall` | 原版 | 给 Agent 写 `semble` 配置。写出的是原版 `semble` / `uvx semble`，**不会**自动改成 `semble-enc` |
| `-V` / `--help` | 原版 | 版本与帮助（版本号仍是 semble 的） |

`search` / `find-related` 的 `path` 默认当前目录，可给多个本地路径或 `https://` git URL。`--content` 可选 `code`（默认）、`docs`、`config`、`all`。

CLI **没有** MCP 握手，候选编码固定为默认表（见第 3 节）。

不带子命令时走 MCP stdio，与原版 `semble` 相同。`--http` / `--port` / `--content` 也是原版 MCP 启动参数。

### 2.2 MCP **【原版工具，本项目启动与握手】**

Agent 配置：`command` 用 `uvx`，`--from` 指向安装目录。环境变量必须带上，否则 uvx 装进隔离环境后找不到包内模型。slim 不要加 `--offline` / `--no-index`，否则 uvx 无法从内部镜像拉依赖。

```json
{
  "mcpServers": {
    "semble": {
      "command": "uvx",
      "args": [
        "--from",
        "C:\\tools\\semble-enc",
        "semble-enc"
      ],
      "env": {
        "SEMBLE_ENC_VENDOR": "C:\\tools\\semble-enc\\vendor",
        "SEMBLE_MODEL_NAME": "C:\\tools\\semble-enc\\vendor\\models\\blink-code-16M-int8",
        "SEMBLE_SPARSE_MODEL_NAME": "C:\\tools\\semble-enc\\vendor\\models\\shimmer",
        "SEMBLE_GRAMMARS_CACHE_DIR": "C:\\tools\\semble-enc\\vendor\\grammars",
        "HF_HUB_OFFLINE": "1"
      }
    }
  }
}
```

也可以把 `command` 写成 `C:\\tools\\semble-enc\\semble-enc.ps1`，脚本会代填上述参数。这是搜代码的默认项。

搜中文文档或记忆时，另起一个 MCP，不要走 `semble-enc.ps1`：这个脚本会把模型写回包内默认代码模型。安装目录不用复制一份。模型只能在启动时用环境变量指定，调用时不能换。两个进程的 `SEMBLE_CACHE_LOCATION` 必须分开，否则会互相覆盖索引。中文文档要用 `--content docs`；默认 `--content code` 不索引 `.md`。

```json
{
  "mcpServers": {
    "semble-enc": {
      "command": "uvx",
      "args": [
        "--from",
        "C:\\tools\\semble-enc",
        "semble-enc"
      ],
      "env": {
        "SEMBLE_ENC_VENDOR": "C:\\tools\\semble-enc\\vendor",
        "SEMBLE_MODEL_NAME": "C:\\tools\\semble-enc\\vendor\\models\\blink-code-16M-int8",
        "SEMBLE_SPARSE_MODEL_NAME": "C:\\tools\\semble-enc\\vendor\\models\\shimmer",
        "SEMBLE_GRAMMARS_CACHE_DIR": "C:\\tools\\semble-enc\\vendor\\grammars",
        "HF_HUB_OFFLINE": "1"
      }
    },
    "semble-enc-zh": {
      "command": "uvx",
      "args": [
        "--from",
        "C:\\tools\\semble-enc",
        "semble-enc",
        "--content",
        "docs"
      ],
      "env": {
        "SEMBLE_ENC_VENDOR": "C:\\tools\\semble-enc\\vendor",
        "SEMBLE_MODEL_NAME": "C:\\tools\\semble-enc\\vendor\\models\\blink-multilingual-64M-int8",
        "SEMBLE_SPARSE_MODEL_NAME": "C:\\tools\\semble-enc\\vendor\\models\\shimmer-multilingual",
        "SEMBLE_GRAMMARS_CACHE_DIR": "C:\\tools\\semble-enc\\vendor\\grammars",
        "SEMBLE_CACHE_LOCATION": "C:\\Users\\<user>\\AppData\\Local\\semble-enc-zh\\Cache",
        "HF_HUB_OFFLINE": "1"
      }
    }
  }
}
```

代码检索继续用默认模型。中文文档、记忆文档用多语言这一对。

| 工具 | 归属 | 作用 |
|---|---|---|
| `search` | 原版 | `query` + `repo`（路径或 https URL，也可列表）。`top_k`、`max_snippet_lines`、`content` 同原版 |
| `find_related` | 原版 | `file_path` + `line`（用 search 结果里的值）+ 同一 `repo` |

本项目**不**给这两个工具加编码参数。要换候选编码，只能在 MCP `initialize` 里传（第 3 节）。多数 Agent 配置只有 `command` / `args` / `env`，发不出自定义握手字段，这时用默认候选表。

### 2.3 索引与缓存

| 项 | 归属 | 说明 |
|---|---|---|
| 首次建索引、之后按 mtime 增量 | 原版 | 单仓或目录为单位；单文件默认上限 1MB（`SEMBLE_MAX_FILE_BYTES`） |
| 忽略目录 / 文件 | 原版规则，**本项目** 读编码 | 认 `.gitignore`、`.sembleignore`、`.git/info/exclude`，以及内置目录如 `.git/`、`node_modules/`、`.venv/`。没有单独的 CLI / 环境变量入口。规则文件按探测编码读，GBK 中文文件名规则因此能生效 |
| 缓存根目录 | **本项目** | 原版路径名后加 `-enc`，不和原版共用 |
| 并行建索引 `SEMBLE_INDEX_WORKERS` | 原版 | CLI 默认 4。子进程靠 **本项目** 的 `semble_enc.pth` 同样走编码探测 |

默认缓存位置：

| 平台 | 原版 | 本项目 |
|---|---|---|
| Linux | `~/.cache/semble` | `~/.cache/semble-enc` |
| macOS | `~/Library/Caches/semble` | `~/Library/Caches/semble-enc` |
| Windows | `%LOCALAPPDATA%\semble\Cache` | `%LOCALAPPDATA%\semble-enc\Cache` |

若设置了原版变量 `SEMBLE_CACHE_LOCATION=/data/idx`，本项目实际使用 `/data/idx-enc`。

## 3. 编码探测 **【本项目】**

源码和忽略规则文件都走同一套探测：BOM →（仅 `.py`）PEP 263 声明 → [chardet 7](https://chardet.readthedocs.io/en/stable/) 在候选列表里打分。原版源码是 UTF-8 + `errors=replace`，忽略规则是 UTF-8 + `errors=ignore`。

默认候选：`utf-8, gb18030, gbk, gb2312, utf-16-le, utf-16-be`。探测到 GBK/GB2312 时按 GB18030 解码。

扩展入口只走 MCP `initialize`，不读用户环境变量。`params._meta.include_encodings` **整表替换**默认值（也认 `capabilities.experimental["semble-enc"].include_encodings`）。空列表或 Python/chardet 不认识的名字会让握手失败。

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-06-18",
    "capabilities": {},
    "clientInfo": { "name": "example", "version": "1" },
    "_meta": {
      "include_encodings": ["utf-8", "gb18030", "gbk", "gb2312", "big5", "utf-16-le", "utf-16-be"]
    }
  }
}
```

未传该字段时用默认表。缓存路径不随编码列表变化。改列表后若结果仍像旧编码，清 `-enc` 缓存再搜。

## 4. 和 csrcidx / 原 semble 的分工

| 要做的事 | 工具 |
|---|---|
| 找函数定义、引用、某文件有哪些符号 | csrcidx `find_definition` / `find_references` / `list_symbols` |
| 搜任意文本、正则、日志字符串、中文精确匹配 | csrcidx `search_code` |
| 按意图 / 自然语言找相关代码 | **semble-enc** 默认模型（检索能力是原版 semble） |
| 搜中文文档、记忆文档 | **semble-enc-zh**：同一安装目录，换多语言模型，`--content docs` |
| 按文件名找文件 | fff |

semble 以单仓或目录为单位建索引，不要对 20G 源码根一次建索引。先缩小到相关仓再搜。

## 5. 注意事项

- 启动必须走 `uvx --from <安装目录> ... semble-enc`（或包装脚本）。直接跑原版 `semble` 仍按 UTF-8 读文件，且会写原版缓存。
- slim 首次运行必须能访问内部镜像。不要给 slim 加 `--offline --no-index`。offline 包才用这两项，并带 `--find-links vendor/wheels`。
- `semble install` 写出的是原版命令。Agent 配置要手改成上面的 uvx 写法。
- 多数 Agent 不会在 `initialize` 里带 `_meta.include_encodings`，此时只能用默认候选表。CLI 同样只用默认表。
- 默认候选不含 Big5 / Shift-JIS。客户端能改握手时再加进 `include_encodings`。
- 无 BOM 的短 UTF-16、以及中文极少的短 GBK 文件，探测可能不准。
- 改候选列表不会自动换缓存目录。结果异常时执行 `clear index` 或删掉 `-enc` 缓存目录。
- 不要和原版 semble 共用同一缓存路径。本项目会在路径名后加 `-enc`；若手动把 `SEMBLE_CACHE_LOCATION` 指到原版目录，会先被改写成 `-enc` 后缀。
- 不处理 Agent **编辑** GBK 文件时的乱码。本项目只保证**建索引时读对**。
- 索引可能落后于刚改的文件；必要时清缓存或等增量。
- 单文件超过 `SEMBLE_MAX_FILE_BYTES`（默认 1MB）会被原版跳过。
- 依赖本机 uv/uvx。slim 包是源码 + 模型，首次运行从内部镜像拉依赖。都不带解释器，也不生成 exe。
- 源码树若未安装 `semble_enc.pth`，索引子进程仍可能按 UTF-8 读。用 `uv run` 或安装后的包。
- 自定义忽略目录写进仓库的 `.gitignore` 或 `.sembleignore`。没有 `--ignore` 参数。规则文件可以是 GBK，但规则本身仍是 gitignore 语法。
- 默认 `blink-code-16M-int8` + `shimmer` 面向代码。中文文档、改写问句、短偏好问句应另起 MCP，改用包内 `blink-multilingual-64M-int8` + `shimmer-multilingual`，并加 `--content docs`。不要用包装脚本启动中文项。两个进程不要共用 `SEMBLE_CACHE_LOCATION`。
- 当前依赖锁在 `semble` 0.9.x。

## 6. 许可

包装器 MIT。运行时从镜像安装的依赖、以及包内模型，保留各自许可（semble MIT、chardet 0BSD、模型见 `vendor/models`）。

# csrcidx

面向大型多仓 C/C++ 工程的代码检索工具：Zoekt 全文索引（内嵌，建索引时在内存里把 GBK 转成 UTF-8）+ GNU Global 符号索引（每个仓一个库），同时提供命令行和 MCP 服务。

## 1. 部署

1. 解压 `csrcidx-<版本>-windows-amd64.zip` 到固定目录，例如 `C:\tools\csrcidx\`。目录内容：

   ```text
   csrcidx.exe
   global\          内置的 GNU Global 6.6.14（adoxa Win32 版，未修改），来源和许可见 global\SOURCE.txt
   verify.ps1       部署验证脚本
   README.md
   ```

   默认使用内置的 Global，不需要另外安装。查找顺序：配置里的 `global_dir` → `csrcidx.exe` 旁的 `global\` → `csrcidx.exe` 同目录 → PATH。`csrcidx status` 里的 `global_source` 显示实际用的是哪一个。

2. 把源码目录、`csrcidx.exe` 所在目录加入 Windows Defender 排除项，否则实时扫描会明显拖慢建索引。

3. 首次建索引（源码根目录是所有仓的上级目录）：

   ```powershell
   C:\tools\csrcidx\csrcidx.exe index D:\src\proj
   ```

   索引写在 `D:\src\proj\.code_index\`。第一次全量较慢，建议下班前启动。之后再执行同一条命令只做增量。索引占盘大约是源码的 3～4 倍，全量重建期间还要再留一份空间。

4. 运行验证脚本，确认各项功能正常：

   ```powershell
   powershell -ExecutionPolicy Bypass -File C:\tools\csrcidx\verify.ps1
   powershell -ExecutionPolicy Bypass -File C:\tools\csrcidx\verify.ps1 -Root D:\src\proj
   ```

   不带 `-Root` 时只在临时目录里生成样例仓做功能检查；带 `-Root` 时额外在真实源码上建索引并测量耗时、索引大小和查询延迟。结果写入当前目录的 `verify-report.txt`。

## 2. 接入 Agent

MCP 配置（默认 stdio，具体字段名以内网 Agent 为准）：

```json
{
  "mcpServers": {
    "csrcidx": {
      "command": "C:\\tools\\csrcidx\\csrcidx.exe",
      "args": ["serve", "--root", "D:\\src\\proj"]
    }
  }
}
```

默认情况下，还没有 `.code_index` 时 `serve` 会直接退出，部分 Agent 会把 MCP 显示为连接失败。需要先连上再让 Agent 调 `reindex` 时，加上 `"--allow-no-index"`。此时查询会提示尚未建索引。

需要定时自动更新时，在 `args` 末尾加 `"--auto-index", "10m"`。也可以用 `"--http", "127.0.0.1:8765"` 改成 Streamable HTTP。

| MCP 工具 | 用途 |
|---|---|
| `find_definition` | 找符号定义。C++ 可传 `Class::method`，会按类名收窄。命中过多时自动只列文件；`output=lines` 强制逐行 |
| `find_references` | 找符号引用，可用 `path_filter` 限定目录。`Class::method` 按方法名查找。命中过多时自动只列文件 |
| `list_symbols` | 列出文件里定义的符号。路径用绝对路径或相对源码根目录，例如 `drivers/sensor/sensor.c` |
| `search_code` | 全文搜索，Zoekt 语法，支持中文和正则。命中过多时自动只列文件；`output=lines` 强制逐行 |
| `find_files` | 按路径正则找文件 |
| `index_status` | 索引状态。体积大约是源码的 3～4 倍 |
| `reindex` | 后台增量更新，可带 `only`、`full` |

MCP 结果默认为节省上下文做了这些精简：路径相对源码根目录（首行 `根目录：…` 给出前缀）；同一文件的命中按文件分组；超长行只保留命中附近约 240 个字符，用 `…` 标出截断；逐行结果默认每个文件最多 20 条。`find_definition`、`find_references`、`search_code` 在命中超过 `max_results` 或超过 30 个文件时，自动改为只列文件和按仓汇总。要强制逐行，传 `output: "lines"`；要看某个文件的全部命中，传 `max_per_file: 0`，或先把范围缩小到该文件。可用 `serve` 参数调整：`--path-style absolute` 改回绝对路径，`--no-group` 取消分组，`--max-line 0` 不截断。Windows 的根目录前缀通常较短，路径节省幅度会比 Linux/macOS 小。

`serve` 常驻期间索引保持加载，并每 5 秒检查一次索引是否更新；命令行查询每次都要重新加载索引，适合偶尔使用。

把下面的规则写进源码根目录的 `AGENTS.md`：

```markdown
## 代码搜索规则（本仓库很大，禁止全仓 grep/rg/Select-String）

先看 docs/repo-map.md 确定相关的仓，再按需求选工具：

1. 按名字找文件 → fff；fff 不可用时用 find_files
2. 找函数、宏、结构体、类的定义 → find_definition（会查全部子仓；只有声明时改用 find_references）。C++ 成员可写 Class::method
3. 找某个符号在哪里被使用 → find_references（会自动合并跨仓结果，不必逐仓查询）。Class::method 按方法名查找，结果可能含其他类的同名方法
4. 看某个文件里有哪些函数 → list_symbols，file 用相对源码根目录的路径，例如 drivers/sensor/sensor.c
5. 搜任意文本、报错或日志字符串、中文、正则 → search_code，尽量加 file:<仓或目录> 缩小范围
6. 已经确定在某个目录里 → rg，并限定在该目录

结果路径相对首行「根目录」；同一文件的命中按 `路径` + 缩进的 `行号:内容` 分组。拿到后直接读取对应行，不要再全仓搜索复核。
命中超过上限或超过 30 个文件时，会自动只列文件和按仓汇总；先看分布，再缩小范围后查逐行结果。要强制逐行，传 output=lines。行末的 `…` 表示该行已截断，需要全文时读文件。逐行结果默认每个文件最多 20 条，需要某个文件的全部命中时传 max_per_file=0。
开头的「注：」表示部分结果是文本近似匹配，或说明这次已自动改为只列文件。末尾若提示截断，会写出总命中数；缩小范围，不要当成全部命中。
索引可能落后于最新改动；刚改过的文件以实际内容为准，必要时先 reindex。
```

## 3. 保持索引最新

| 方式 | 命令 |
|---|---|
| 全仓增量 | `csrcidx index D:\src\proj` |
| 只检查部分仓 | `csrcidx index D:\src\proj --only drivers\sensor --only kernel`（须已有完整索引；路径不存在会报错） |
| 后台执行 | 加 `--detach`，立即返回，日志在 `.code_index\logs\index.log` |
| 全部重建 | 加 `--full`，只在索引异常时使用 |
| git 钩子 | `csrcidx hooks install D:\src\proj`，提交、合并、切换分支、rebase 后自动后台更新该仓 |
| Agent 触发 | MCP 工具 `reindex` |

`hooks install` 只写各仓本地的 `.git\hooks\`，不覆盖已有的同名钩子；`hooks uninstall` 只删除自己写入的。设置了 `core.hooksPath` 的仓会跳过并列出。

同一时刻只有一个进程建索引，后来的默认排队；加 `--no-wait` 则直接退出（退出码 3）。

## 4. 命令行查询

在源码根目录或其子目录下执行，或加 `--root`。`--root` 指向子目录时，会向上找到含 `.code_index` 的源码根：

```powershell
csrcidx def sensor_init              # 定义，可用正则，-i 忽略大小写
csrcidx def SensorMgr::Start         # C++ 限定名：定义按类名收窄
csrcidx ref sensor_init --path drivers\sensor
csrcidx symbols drivers\sensor\sensor.c   # 也可在该文件所在目录执行 csrcidx symbols sensor.c
csrcidx grep "初始化失败 file:\.c$" -C 2
csrcidx file "sensor.*\.h$"
csrcidx status
```

逐行结果默认为 `绝对路径:行号:内容`，GBK 文件的内容已转成 UTF-8。`grep` / `def` / `ref` 在命中超过 `--max` 或超过 30 个文件时，默认自动改成只列文件。需要时用下面的选项：

| 选项 | 说明 |
|---|---|
| `--rel` | 路径相对源码根目录，开头写一行根目录 |
| `--group` | 同一文件多处命中时，路径单独一行，下面是 `  行号:内容` |
| `--max-line N` | 每行内容最多保留 N 个字符，超出的用 `…` 标记，匹配处尽量保留 |
| `--files` | 只列每个文件的命中行数和按仓汇总（`grep` / `def` / `ref`）；`--max` 表示最多列出的文件数 |
| `--lines` | 强制逐行，命中再多也不自动改成只列文件 |
| `--max-per-file N` | 逐行结果里每个文件最多 N 条，默认 20；`0` 表示不限制 |

例如 `csrcidx ref kmalloc --rel --max 20`：命中很多时会先给出引用分布；再用 `--path` 或 `file:` 缩小范围。若要一次拉出逐行结果，加 `--lines`；若要某个文件的全部命中，加 `--lines --max-per-file 0`。

控制台里直接显示不受代码页影响。输出被重定向或管道接收时（例如 PowerShell 5.1 里 `| Select-String`），默认按控制台输出代码页编码，936 下输出 GBK，避免乱码。可用环境变量 `CSRCIDX_OUTPUT_ENCODING` 强制为 `utf-8` 或 `gbk`。MCP 通道始终是 UTF-8。

## 5. 配置

默认零配置。需要调整时写 `.code_index\config.json`，改动后执行一次 `csrcidx index`：

| 字段 | 默认值 | 说明 |
|---|---|---|
| `include_ext` | 常见源码、脚本、配置、文档扩展名 | 建全文索引的扩展名 |
| `include_names` | `Makefile`、`CMakeLists.txt` 等 | 没有扩展名、按文件名收录的文件 |
| `prune_top` | `out`、`build`、`output` | 只在根目录和每个仓根目录下跳过 |
| `prune_any` | `.git`、`.repo`、`.svn`、`.code_index`、`node_modules` | 任何层级都跳过 |
| `skip_hidden` | `true` | 跳过以 `.` 开头的目录 |
| `units` | 空 | 显式指定仓目录；为空时按 `.repo/project.list` 和 `.git` 自动识别 |
| `unit_depth` | `0` | 大于 0 时，该深度的目录也各自作为一个仓；源码根目录本身是一个超大仓时使用，例如 Linux 内核用 2 |
| `max_file_size` | 2097152 | 全文索引的单文件上限（字节） |
| `bucket_mb` | 16 | 大仓按约这个大小拆成多个分桶，改一个文件只重建所在分桶 |
| `global_dir` | 空 | 改用自己的 Global，填 `gtags.exe`、`global.exe` 所在目录（也会找其下的 `bin`）；配置后只用这里的 |
| `global_force_cpp` | `true` | `.h` 按 C++ 解析 |
| `parallelism` | 0 | 同时构建的仓数和分桶数，0 表示自动（CPU 核数的一半，最多 4） |

## 6. 已知限制

- **UTF-16 文件**：分两种情况。
  - **有 BOM**（文件开头 `FF FE` 为 UTF-16 LE，`FE FF` 为 UTF-16 BE）：建全文索引时会转成 UTF-8，`grep` / `search_code` 可用。GNU Global 直接读磁盘上的原始文件，解析不了 UTF-16（ASCII 字符之间夹着 `0x00`），所以 `def` / `ref` / `symbols` 查不到其中的符号。`verify.ps1` 把这项记为警告，不算失败。
  - **没有 BOM**：当前按二进制处理（前 8000 字节里出现 `0x00` 即跳过），全文和符号都不入索引。
  - 规避：把这类源文件另存为 UTF-8 或 GBK。Visual Studio 若把文件存成 Unicode，就可能碰到这项。仓库源码若都是 GBK 或 UTF-8，通常不会出现。
- **GBK 生僻字**：少数生僻字的第二个字节是 `0x5C`，紧挨在双引号前面时，Global 可能漏掉其后的符号。csrcidx 会识别这类文件，`def` 时用全文索引补充，`index` 和 `status` 会报告数量。
- **编码判断**：合法 UTF-8 优先；其余按 GB18030 解码。碰巧是合法 UTF-8 的短 GBK 文本会被当成 UTF-8；没有 BOM 的其他编码会显示为乱码。无 BOM 的 UTF-16 见上一项。
- **近似结果**：结果开头出现 `注：` 时，说明部分结果来自文本近似匹配（例如某个仓的符号索引建立失败），不如语法解析准确。`Class::method` 的处理说明也会以 `注：` 开头。
- **C++ 限定名**：Global 只按方法名 `Start` 记录，不能直接查 `SensorMgr::Start`。`def` / `find_definition` 会先查 `Start`，再按类名收窄；类内联定义根据所在类体判断。收窄不到时退回全部同名定义。`ref` / `find_references` 仍按方法名查找，因为调用处通常是 `obj.Start()`。
- **高频符号较慢**：`def` / `ref` 先用全文索引找出含该符号的仓，再对每个候选仓各起一次 `global`（并发 8）。`main`、`init` 这类几乎每个仓都有的符号，候选仓接近全部，耗时与候选仓数大致成正比。Windows Server 2022 复测：198 个单元的多仓语料上 `ref memcpy` 2.72 秒、`def kmalloc` 0.33 秒；Linux 内核拆成 611 个单元后，`def kmalloc` 约 3.8 秒、`ref kmalloc` 约 4 秒（mac 上 `ref kmalloc` 0.64–0.94 秒）。已知相关目录时用 `--path`（`ref`）或 `path_filter`（`find_references`）限定。当前不做改动。
- **统计触顶**：`grep` / `search_code` 命中极多时（Zoekt 单次查询上限 20 万条匹配），输出写成 `≥N`，并提示统计已触顶。此时总数是下限、每次查询可能不同，只列文件时按命中数的排序也是近似的；加 `file:<目录>` 缩小范围后总数即精确。符号查询不受此限。
- **Global 版本**：内置的是 32 位构建。单个仓的符号库超过 2GB 时可能出问题；这种情况目前没有遇到，必要时用 `global_dir` 换成 64 位构建（如 MSYS2 的 `mingw-w64-ucrt-x86_64-global`，需连同依赖 DLL）。

## 7. 故障排查

| 现象 | 处理 |
|---|---|
| `未找到 gtags/global` | 确认解压完整，`global\` 目录在 `csrcidx.exe` 旁边；或配置 `global_dir` |
| `配置的 global_dir 中没有 gtags/global` | 路径写错，或目录里缺少其中一个程序 |
| `status` 里 `symbol_errors` 不为空 | 查看对应仓的错误信息；修复后重新 `index` 会只补建符号索引 |
| 建索引很慢 | 检查 Defender 排除项；确认源码在本地磁盘 |
| `serve` 启动后 Agent 显示 MCP 失败 | 默认无索引会退出。先执行 `csrcidx index`，或给 `serve` 加 `--allow-no-index` |
| `--only` 报路径不存在 | 传入已有仓目录或仓内路径；首次建索引不要带 `--only` |
| `symbols` / `list_symbols` 报找不到文件 | 使用相对源码根目录的路径，例如 `drivers/sensor/sensor.c`，不要只写仓内相对路径 |
| `status --root` 子目录提示未建索引 | 查询和 `serve` 会向上解析；请确认上级目录已执行过 `index` |
| `.code_index` 越来越大 | 旧分片在 `serve` 仍占用时暂时删不掉，`serve` 加载新索引后会自动清理；没有 `serve` 在运行时执行一次 `index` 也会清理 |
| 钩子没有生效 | 看 `.code_index\logs\index.log`；确认仓没有设置 `core.hooksPath` |
| PowerShell 5.1 管道里中文乱码 | 设置 `CSRCIDX_OUTPUT_ENCODING=utf-8`，或改用 PowerShell 7 |

## 8. Windows 验证清单（M3）

`verify.ps1` 覆盖前 6 项。其余需要在真实仓库上人工确认：

1. 内置 Global 能建库、查询，`global_source` 为 `内置`。
2. GBK、UTF-8 BOM、带 BOM 的 UTF-16 文件和中文路径都能用全文搜索搜到。UTF-16 的符号查询允许失败，见第 6 节。
3. 增量、`--only`、分桶、`--detach` 正常。
4. git 钩子提交后自动更新。
5. `serve` 常驻期间重建索引，结果更新，旧分片被回收（Windows 上文件被映射时删不掉，这是重点）。
6. PowerShell 5.1 管道输出不乱码。
7. 真实仓库：全量耗时、无变更检查耗时、索引占盘大小、查询延迟（`-Root` 会输出）。
8. 内网 Agent 通过 stdio 连接 `serve`，能看到并调用全部工具。

## 9. 构建

需要 Go 1.26 及以上，构建机可联网（或已有模块缓存）：

```sh
./build.sh 0.1.0
```

生成 Windows、Linux、macOS 三个平台的可执行文件，以及内置 Global 的 Windows 发布包，都在 `dist/`。`fetch-global.sh` 下载 adoxa 的 Global 并校验 sha256。

## 10. 许可

这一节是再分发时要遵守的许可说明，不是说当前用法已经违法。

- csrcidx 内嵌 Zoekt，Zoekt 以 Apache-2.0 发布。
- 发布包附带的 GNU Global 是独立的可执行文件，csrcidx 通过命令行调用它，没有修改 Global，也没有把它链进 `csrcidx.exe`。Global 以 GPLv3 发布。
- 内网自己使用时，保留 `global\` 目录里的许可文件和 `global\SOURCE.txt` 即可。
- 如果把发布包交给公司以外的人，必须继续附带这些许可文件，并按 GPLv3 提供 Global 的源码获取方式（见 `global\SOURCE.txt`）。不要只发 `csrcidx.exe` 而丢掉 `global\`。

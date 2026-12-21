# ai-tools-dist

打包好的发布产物，供直接下载。源码不在本仓库。

## csrcidx

大型多仓 C/C++ 工程的代码检索工具。使用说明见 [csrcidx/README.md](csrcidx/README.md)。

| 文件 | 平台 |
|---|---|
| [csrcidx/csrcidx-0.1.0-dev-windows-amd64.zip](csrcidx/csrcidx-0.1.0-dev-windows-amd64.zip) | Windows 发布包（含 `csrcidx.exe`、内置 GNU Global、`verify.ps1`、说明） |
| [csrcidx/csrcidx-windows-amd64.exe](csrcidx/csrcidx-windows-amd64.exe) | Windows amd64 可执行文件 |
| [csrcidx/csrcidx-linux-amd64](csrcidx/csrcidx-linux-amd64) | Linux amd64 |
| [csrcidx/csrcidx-darwin-arm64](csrcidx/csrcidx-darwin-arm64) | macOS arm64 |

Windows 部署请用 zip 包，不要只拿 `csrcidx-windows-amd64.exe`：符号检索依赖包内的 `global\`。

Linux / macOS 产物只有可执行文件，不含 GNU Global。只用全文搜索可以直接跑；要用定义/引用，需要自行安装 `gtags` 和 `global`。

### SHA256

```text
0e681f5a769d6ff146dcac78670ac9c694d4ffc15dfa7ce53e0e29eb10764aff  csrcidx-0.1.0-dev-windows-amd64.zip
bc2d4cb91b8a7153571b123c7bf384a14ff49cd6d85484a6d8ccebb42473d499  csrcidx-windows-amd64.exe
05b47c15a73059859040de0d60132223dea97cd86eada6057acf8980b6533abc  csrcidx-linux-amd64
1947b7923a87c22baa04148caa7a5049ea641f0b97d8eacfe197164ad5148350  csrcidx-darwin-arm64
```

Windows 发布包内含未修改的 GNU Global 6.6.14（GPLv3），许可见包内 `global\share\gtags\COPYING` 和 `global\SOURCE.txt`。

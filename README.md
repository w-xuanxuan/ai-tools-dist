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
d9bb61784745dd72bb3d7bf386a538ff45e163ff6bd7e00a05bdd2ad27113bb2  csrcidx-0.1.0-dev-windows-amd64.zip
33e5b548f4fefbecbf58cf3678f1d50d564968c0f34fe86a4fdab50fc6af0372  csrcidx-windows-amd64.exe
ba5254fc0f0a90c8aef438593728d639efac874933ddc7c296cea1b7edf83885  csrcidx-linux-amd64
97b7108c790f84391038849ced468d486d14bd161957ea400986f06b00876202  csrcidx-darwin-arm64
```

Windows 发布包内含未修改的 GNU Global 6.6.14（GPLv3），许可见包内 `global\share\gtags\COPYING` 和 `global\SOURCE.txt`。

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
8b28986b27451de6934a7997443cbd7b8750b24f8425e7e52b0c168b94e3cb35  csrcidx-0.1.0-dev-windows-amd64.zip
74b8a86e5bf1a99c2b9758aa64dd4982ff9a1b74b9759da686017341480d2bf5  csrcidx-windows-amd64.exe
5a081d696c7b1fbdcf4c9bb539777413b7728675f8f456da33425df616e55120  csrcidx-linux-amd64
3a06c7629f9b48943feef1153a95e1d0263fb81e7238e4c460b25a209f0ba377  csrcidx-darwin-arm64
```

Windows 发布包内含未修改的 GNU Global 6.6.14（GPLv3），许可见包内 `global\share\gtags\COPYING` 和 `global\SOURCE.txt`。

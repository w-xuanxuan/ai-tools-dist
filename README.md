# ai-tools-dist

打包好的发布产物，供直接下载。源码不在本仓库。

## codeidx

大型多仓 C/C++ 工程的代码检索工具。

| 文件 | 平台 |
|---|---|
| [codeidx/codeidx-0.1.0-dev-windows-amd64.zip](codeidx/codeidx-0.1.0-dev-windows-amd64.zip) | Windows 发布包（含 `codeidx.exe`、内置 GNU Global、`verify.ps1`、说明） |
| [codeidx/codeidx-windows-amd64.exe](codeidx/codeidx-windows-amd64.exe) | Windows amd64 可执行文件 |
| [codeidx/codeidx-linux-amd64](codeidx/codeidx-linux-amd64) | Linux amd64 |
| [codeidx/codeidx-darwin-arm64](codeidx/codeidx-darwin-arm64) | macOS arm64 |

Windows 部署请用 zip 包，不要只拿 `codeidx-windows-amd64.exe`：符号检索依赖包内的 `global\`。

### SHA256

```text
fd7c8c19610f4c211ba005bb280111aa47a4521b772fc79da16499037b3fcf08  codeidx-0.1.0-dev-windows-amd64.zip
bdbe174de0b7d337afd15cfd80844bcaad73f9a050438010b91f8f819d52d3cf  codeidx-windows-amd64.exe
7b4f239ac1b23c3507bb217f8a754f978c2ff196eaee27d0352ee2ad8a9c896f  codeidx-linux-amd64
dcae96dde00cd09ff1792d2debc04db34fffd6bbb452699e0d7d2fbcd9c90616  codeidx-darwin-arm64
```

Windows 发布包内含未修改的 GNU Global 6.6.14（GPLv3），许可见包内 `global\share\gtags\COPYING` 和 `global\SOURCE.txt`。

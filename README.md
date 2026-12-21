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
6208093b613a78570016551e76830e15ca3a0037977a6d0be0dc741a621d318d  csrcidx-0.1.0-dev-windows-amd64.zip
ff34fe6d592fbc512c651bb91ad91673ecee493ffb961d106fbe257745ca5c70  csrcidx-windows-amd64.exe
238801a4343eb4167fc076850bbeb548e9bd5f7790f6fe3d7b3dbc063a2b97b9  csrcidx-linux-amd64
c387fb767bc37fad7effb45fa73f092680890e7bfaba0861a9111eb2487f4d23  csrcidx-darwin-arm64
```

Windows 发布包内含未修改的 GNU Global 6.6.14（GPLv3），许可见包内 `global\share\gtags\COPYING` 和 `global\SOURCE.txt`。

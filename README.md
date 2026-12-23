# ai-tools-dist

打包好的发布产物，供直接下载。源码不在本仓库。

## semble-enc

semble 的多编码包装：读文件时探测 GBK / UTF-8 / UTF-16。使用说明见 [semble-enc/README.md](semble-enc/README.md)。

| 文件 | 平台 |
|---|---|
| [semble-enc/semble-enc-0.1.0-windows-amd64.zip](semble-enc/semble-enc-0.1.0-windows-amd64.zip) | Windows amd64 slim 包（源码 + 代码/多语言模型；首次运行从内部镜像拉依赖；需本机 uv/uvx） |

### SHA256

```text
dfebf1ce4457d63a2d83b4b6581450117f8d76e51ae3087477da73b9085bb32a  semble-enc-0.1.0-windows-amd64.zip
```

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
979f5b88c60a96b9284b957ccb2cfe8ac6df1bb7a21bc81682aab63878a36610  csrcidx-0.1.0-dev-windows-amd64.zip
d0ecc1d049738343eabfafc97c0b39e7593da08f56a4e461838d0649a9f11a10  csrcidx-windows-amd64.exe
c35f5a630fa8107c1d7794ff074bf06d229e2b64b6ad6b3149ee5460fc95662f  csrcidx-linux-amd64
b4a875428ce83a791145645bd668f3633c49f94a9df35236213d521797953ad8  csrcidx-darwin-arm64
```

Windows 发布包内含未修改的 GNU Global 6.6.14（GPLv3），许可见包内 `global\share\gtags\COPYING` 和 `global\SOURCE.txt`。

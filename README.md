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
13fd8c1faa71f593c18c43f81b04bc95d7db80bb394d06781451b30804c0631f  csrcidx-0.1.0-dev-windows-amd64.zip
a1ee8f948e15104d6269c7b73abc74b573f62ea541d3ccf19b7dc21b6336e119  csrcidx-windows-amd64.exe
0ca05a06618c7e3e9d1a8189503c5c0f166fdc21e51ed031e92fca044a5f7eda  csrcidx-linux-amd64
c394428f384f783fb79221b88a8ed0bbde5961cd47400a171664b82a9fa4bb04  csrcidx-darwin-arm64
```

Windows 发布包内含未修改的 GNU Global 6.6.14（GPLv3），许可见包内 `global\share\gtags\COPYING` 和 `global\SOURCE.txt`。

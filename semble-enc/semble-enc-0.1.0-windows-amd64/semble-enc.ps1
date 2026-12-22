# 作用：Windows 离线启动。设 vendor / 模型环境变量后转调 uvx，MCP 与 CLI 都是原版 semble。
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:SEMBLE_ENC_VENDOR = Join-Path $Root "vendor"
$Dense = Join-Path $Root "vendor\models\blink-code-16M-int8\config.json"
if (Test-Path $Dense) {
    $env:SEMBLE_MODEL_NAME = Join-Path $Root "vendor\models\blink-code-16M-int8"
}
$Sparse = Join-Path $Root "vendor\models\shimmer\config.json"
if (Test-Path $Sparse) {
    $env:SEMBLE_SPARSE_MODEL_NAME = Join-Path $Root "vendor\models\shimmer"
}
$env:SEMBLE_GRAMMARS_CACHE_DIR = Join-Path $Root "vendor\grammars"
$Wheels = Join-Path $Root "vendor\wheels"
$env:UV_FIND_LINKS = $Wheels
$env:HF_HUB_OFFLINE = "1"
$env:HF_HUB_DISABLE_TELEMETRY = "1"
$uvx = Get-Command uvx -ErrorAction SilentlyContinue
if ($uvx) {
    & uvx --offline --no-index --from $Root --find-links $Wheels semble-enc @args
    exit $LASTEXITCODE
}
$uv = Get-Command uv -ErrorAction SilentlyContinue
if ($uv) {
    & uv run --offline --no-index --directory $Root --find-links $Wheels --with-editable $Root semble-enc @args
    exit $LASTEXITCODE
}
Write-Error "semble-enc: need uv or uvx on PATH"

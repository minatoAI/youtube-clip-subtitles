$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
$root=(New-Item -ItemType Directory -Force .video-tools).FullName
$env:UV_CACHE_DIR=Join-Path $root cache
$env:UV_PYTHON_INSTALL_DIR=Join-Path $root python
$env:UV_PYTHON_PREFERENCE='only-managed'
$env:UV_LINK_MODE='copy'
$env:PYTHONUTF8='1'
$env:TEMP=$env:TMP=$root
$env:UV_NO_CONFIG='1'
$env:UV_NO_PROGRESS='1'
$python=Join-Path $root 'env/Scripts/python.exe'
if (!(Test-Path -LiteralPath $python)) {
    uv python install 3.12 --no-bin
    $base=Get-ChildItem "$root/python/cpython-3.12*/python.exe" | Select-Object -First 1
    if (!$base) { throw 'Missing workspace Python' }
    uv venv --python $base.FullName (Join-Path $root env)
}
$deps=@()
if (!$env:VIDEO_FFMPEG) {
    $env:VIDEO_FFMPEG=(Get-Command ffmpeg -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Source
}
$helpOnly=($args -contains '--help' -or $args -contains '-h')
if (!$helpOnly -and !$env:VIDEO_FFMPEG -and $args[0] -in 'download','cut','burn','audio','inspect','verify') {
    if (!(Test-Path "$root/env/Lib/site-packages/imageio_ffmpeg/__init__.py")) { $deps+='imageio-ffmpeg' }
}
if (!$helpOnly -and $args[0] -in 'download','formats','captions' -and !(Test-Path "$root/env/Lib/site-packages/yt_dlp/__init__.py")) {
    $deps+='yt-dlp[default]'
}
if ($deps.Count) { uv pip install --python $python @deps }
$PSNativeCommandUseErrorActionPreference=$false
& $python -IB -X utf8 (Join-Path $PSScriptRoot video.py) @args
exit $LASTEXITCODE

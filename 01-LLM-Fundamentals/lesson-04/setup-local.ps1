$ErrorActionPreference = 'Stop'
$moduleRoot = Split-Path $PSScriptRoot -Parent
$localRoot = Join-Path $moduleRoot '.local'
$version = '0.40.26'
$archive = Join-Path $localRoot 'ollama-windows-amd64.zip'
$expectedHash = '29af00634c3e9122d0c48bc4973b96b5a1fd62ce359b0a25043c36c522bfc891'
New-Item -ItemType Directory -Force $localRoot | Out-Null
if (-not (Test-Path -LiteralPath $archive)) {
    Invoke-WebRequest "https://github.com/ollama/ollama/releases/download/v$version/ollama-windows-amd64.zip" -OutFile $archive
}
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash -ne $expectedHash) {
    throw 'Ollama archive checksum mismatch; do not execute it.'
}
$executable = Join-Path $localRoot 'ollama/ollama.exe'
if (-not (Test-Path -LiteralPath $executable)) {
    Expand-Archive -LiteralPath $archive -DestinationPath (Join-Path $localRoot 'ollama')
}
Write-Output "Portable Ollama ready: $executable"

$ErrorActionPreference = 'Stop'
$moduleRoot = Split-Path $PSScriptRoot -Parent
$localRoot = Join-Path $moduleRoot '.local'
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:OLLAMA_MODELS = Join-Path $localRoot 'models'
$env:OLLAMA_NO_CLOUD = '1'
$executable = Join-Path $localRoot 'ollama/ollama.exe'
if (-not (Test-Path -LiteralPath $executable)) { throw 'Run setup-local.ps1 first.' }
try {
    $existing = Invoke-RestMethod 'http://127.0.0.1:11434/api/version' -TimeoutSec 2
} catch { $existing = $null }
if ($existing) { throw 'A server already uses port 11434. Inspect it before starting this lab server.' }
$process = Start-Process -FilePath $executable -ArgumentList 'serve' -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput (Join-Path $localRoot 'server.out.log') `
    -RedirectStandardError (Join-Path $localRoot 'server.err.log')
$process.Id | Set-Content (Join-Path $localRoot 'server.pid')
Write-Output "Started loopback-only Ollama, PID $($process.Id)."

# Back up hosts, route Nike+ historical domains to 127.0.0.1, and trust the
# local self-signed certificate. Run PowerShell as Administrator.
#
# Rollback:
#   1. Remove the "# dummy Nike+ Connect route to local dummy server" block from
#      C:\Windows\System32\drivers\etc\hosts.
#   2. Remove the imported certificate from Cert:\LocalMachine\Root.
$ErrorActionPreference = "Stop"

$repo = Resolve-Path (Join-Path $PSScriptRoot "..")
$hostsPath = Join-Path $env:SystemRoot "System32\drivers\etc\hosts"
$crtPath = Join-Path $repo "certs\local.crt"
$evidenceDir = Join-Path $repo "evidence"
New-Item -ItemType Directory -Force -Path $evidenceDir | Out-Null
$backupPath = Join-Path $evidenceDir ("hosts.backup-{0}.txt" -f (Get-Date -Format "yyyyMMdd-HHmmss"))

Copy-Item -LiteralPath $hostsPath -Destination $backupPath -Force
Write-Host "hosts backup: $backupPath"

$entryLines = @(
    "# dummy Nike+ Connect route to local dummy server",
    "127.0.0.1 api.nike.com",
    "127.0.0.1 nikeplus.nike.com",
    "127.0.0.1 plus.nike.com",
    "127.0.0.1 nike.com",
    "127.0.0.1 api.nikeplus.nike.com",
    "127.0.0.1 prd-msp-keryx.nike.com"
)

$existing = Get-Content -LiteralPath $hostsPath
$missing = $entryLines | Where-Object { $_ -notin $existing }
if ($missing) {
    Add-Content -LiteralPath $hostsPath -Value $missing -Encoding ASCII
    Write-Host "appended $($missing.Count) hosts line(s)"
} else {
    Write-Host "hosts entries already present"
}

$cert = Import-Certificate -FilePath $crtPath -CertStoreLocation "Cert:\LocalMachine\Root"
Write-Host "cert thumbprint: $($cert.Thumbprint)"
Write-Host "cert subject: $($cert.Subject)"

Write-Host "--- hosts tail ---"
Get-Content -LiteralPath $hostsPath -Tail 10

foreach ($h in @("api.nike.com", "nikeplus.nike.com", "plus.nike.com", "prd-msp-keryx.nike.com")) {
    $ip = [Net.Dns]::GetHostEntry($h).AddressList | ForEach-Object { $_.ToString() }
    Write-Host "resolve $h -> $($ip -join ', ')"
}

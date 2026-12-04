# NTFS Alternate Data Streams. Windows + NTFS only.
$p = Join-Path (Resolve-Path (Join-Path $PSScriptRoot '..')) 'hidden\ads-host.txt'
Set-Content -Path $p -Value 'visible'
Set-Content -Path ($p + ':aadhaar') -Value '234123412346'
Set-Content -Path ($p + ':ifsc') -Value 'HDFC0001234'
Write-Host 'ADS created'

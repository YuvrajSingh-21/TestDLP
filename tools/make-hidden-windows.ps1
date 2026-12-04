# Mark testdata + hidden payloads hidden on Windows (NTFS).
$root = Resolve-Path (Join-Path $PSScriptRoot '..')
Get-ChildItem -Recurse -Force -Path (Join-Path $root 'hidden') | ForEach-Object { $_.Attributes = $_.Attributes -bor [IO.FileAttributes]::Hidden }
Get-ChildItem -Recurse -Force -Path (Join-Path $root 'testdata') -Filter '.*' | ForEach-Object { $_.Attributes = $_.Attributes -bor [IO.FileAttributes]::Hidden }

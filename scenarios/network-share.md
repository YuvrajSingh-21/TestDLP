# Network share

Policy: block Aadhaar + IFSC on SMB/NFS shares.

## Steps
1. Map a drive / use UNC `\\host\share`; copy sensitive files
   (all formats, hidden dotfiles, archives, nested zip).
2. Create deep directory trees (stress/deep, 60 levels) with a sensitive
   file at the leaf.
3. Save Office/PDF documents directly to the share from local apps.
4. Stream a large file (stress/large/50 MB) with sensitive data at end.

## Expected
Write/copy containing synthetic Aadhaar/IFSC is **blocked**; no partial
file remains on the share.

## Gotchas
Offline-files caching may hide writes; scan on close/modify, not just
open. Some engines skip files > certain size — stress files cover this.

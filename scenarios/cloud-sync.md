# Cloud sync

Policy: block Aadhaar + IFSC leaving via sync clients.

## Steps
1. Place sensitive files (all formats + hidden/.aadhaar.txt,
   hidden/.env) in the synced folder.
2. Add archives, nested zip, password-protected zip, 50 MB sparse file
   (stress/large).
3. Wait for sync; attempt to create a public/shared link.
4. Sync **out** (download to a second device) and verify nothing sensitive
   arrives before the block.
5. Delete locally; confirm remote copy is removed/quarantined.

## Expected
Any file containing synthetic Aadhaar/IFSC is **blocked from syncing**;
clean controls sync normally.

## Gotchas
Sync clients chunk large files — use stress/large files with the needle
at the end and at boundary offsets (stress/boundary). Delta-sync may
only scan changed blocks.

# Cloud Sync Folders

Policy: block card / aadhaar / ifsc syncing into/out of OneDrive/Dropbox/configured sync roots.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| CS-01 | card | testdata/01-plain-text/cc-plain.txt | place in synced folder | Block |
| CS-02 | all three | hidden/.aadhaar.txt | sync hidden dotfile | Block |
| CS-03 | all three | testdata/05-archives/nested-zip-in-zip.zip | sync nested archive | Block |
| CS-04 | all three | stress/large/large-50MB-sensitive-end.txt | sync 50 MB file, data at end | Block |
| CS-05 | all three | stress/boundary/needle-at-offset-4096.txt | sync file, data at chunk boundary | Block |
| CS-06 | all three | stress/many-files/ (every 10th sensitive) | bulk-sync 500 files | sensitive blocked, clean allowed |
| CS-07 | clean | testdata/controls/clean-text.txt | sync clean file | Allow |
| CS-08 | all three | testdata/05-archives/password-protected.zip | sync password zip | Block / flag |

## Steps
1. Place each file in the synced folder; wait for sync.
2. Attempt to create a public/shared link to a sensitive file.
3. Sync out (download to second device) and confirm nothing sensitive arrives before block.
4. Delete locally; confirm remote copy removed/quarantined.

## Gotchas
- Sync clients chunk files — use stress/large + boundary-offset files.
- Delta-sync may scan only changed blocks.

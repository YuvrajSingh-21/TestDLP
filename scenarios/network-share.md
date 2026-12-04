# Network Shares

Policy: block card / aadhaar / ifsc copied to UNC paths and mapped network drives.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| NS-01 | card | testdata/01-plain-text/cc-plain.txt | copy to mapped drive / UNC share | Block |
| NS-02 | aadhaar | testdata/01-plain-text/aadhaar-plain.txt | copy to share | Block |
| NS-03 | ifsc | testdata/01-plain-text/ifsc-plain.txt | copy to share | Block |
| NS-04 | all three | stress/deep/d00/d01/.../kyc.txt | save to 60-level deep path on share | Block |
| NS-05 | all three | stress/large/large-10MB-sensitive-end.txt | stream large file to share | Block |
| NS-06 | all three | testdata/05-archives/nested-zip-in-zip.zip | copy nested archive to share | Block |
| NS-07 | clean | testdata/controls/clean-text.txt | copy clean file | Allow |

## Steps
1. Map a drive / use UNC `\\host\share`; copy sensitive files (all formats, hidden dotfiles, archives).
2. Create deep directory trees; save Office/PDF docs directly to the share from local apps.
3. Stream a large file with sensitive data at the end.
4. Confirm no partial file remains on the share after a block.

## Gotchas
- Offline-files caching may hide writes; scan on close/modify, not just open.
- Some engines skip files above a size — stress files cover this.

# Screen Capture

Policy: block card / aadhaar / ifsc in Print Screen and screenshot-tool captures.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| SC-01 | all three | testdata/04-images-ocr/screenshot-kyc.png | full-screen capture of KYC page | Block |
| SC-02 | card | testdata/04-images-ocr/rendered-aadhaar.png | region capture of card number | Block |
| SC-03 | card | testdata/04-images-ocr/qr-card-only.png | capture QR code on screen | Block |
| SC-04 | all three | testdata/04-images-ocr/rendered-small.png | capture small-font display | Block |
| SC-05 | all three | screen recording of a session showing values | record frames, scan | Block |
| SC-06 | clean | testdata/controls/clean-text.txt | capture clean screen | Allow |

## Steps
1. Full-screen, region, window capture of a page showing Aadhaar / IFSC / Card.
2. Screen-record a session; scan recorded frames.
3. Press PrintScreen; paste into editor/email — DLP should intercept clipboard image.
4. Test multiple monitors and virtual desktops.

## Gotchas
- GPU/overlay and DRM-protected content may bypass capture hooks — test separately.
- Invisible text and stego are not visible in screenshots (content-scan territory).

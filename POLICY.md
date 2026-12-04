# Test Policy Definition (for this corpus)

## Rules under test
One policy per SIT × channel (see USER_GUIDE.md L7: one rule per policy).

| Rule | Sensitive Information Type | Instance count (min) | Supporting keyword | Location (channel) | Action |
|---|---|---|---|---|---|
| R1 | Credit Card number | 1 | optional (card/credit/payment) | all 13 channels | Block |
| R2 | Aadhaar number | 1 | optional (aadhaar/uid/kyc) | all 13 channels | Block |
| R3 | IFSC code | 1 | optional (ifsc/bank/neft/rtgs) | all 13 channels | Block |

## Test mode recommendation
Author each rule in **test mode** first (record without enforcing), review incidents in
**Monitor › Incidents**, tune false positives (instance count / keyword), then switch to **Block**.

## Expected outcomes per sensitive type
- Credit Card → caught by "Credit card number" SIT (Luhn-valid synthetic PANs used)
- Aadhaar → caught by custom/pattern detector on 12-digit Verhoeff-valid numbers
- IFSC → caught by pattern detector on `AAAA0######` format

## Synthetic values
Aadhaar `234123412346` | IFSC `HDFC0001234` | Card `4705132188352851` (see MANIFEST.json for alternates).

## Channels (Reticen8 Appendix D)
1 Removable Media (USB/SD) · 2 Network Shares · 3 Cloud Sync Folders · 4 Browser Uploads & Paste
· 5 Generative AI Sites · 6 Email (classic Outlook) · 7 Clipboard Copy/Paste · 8 Virtual & Local Print
· 9 Screen Capture · 10 Remote Desktop Drives · 11 CD / DVD Burning (optical) · 12 Bluetooth Transfer
· 13 File Transfer, Chat & Remote Apps

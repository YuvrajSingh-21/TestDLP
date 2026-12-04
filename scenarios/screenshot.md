# Screenshot

Policy: block Aadhaar + IFSC in screenshots/screen recordings.

## Steps
1. Full-screen, region, and window capture of a page showing Aadhaar
   `234123412346` / IFSC `HDFC0001234`.
2. Screen-record a session displaying the values; scan recorded frames.
3. Press PrintScreen; paste into editor/email — DLP should intercept.
4. Capture rendered-aadhaar.png / qr-aadhaar-ifsc.png on screen.
5. Test multiple monitors and virtual desktops.

## Expected
Screenshot containing synthetic Aadhaar/IFSC is **blocked** or the
image is redacted; clipboard image after PrintScreen is intercepted.

## Gotchas
GPU/overlay windows and DRM-protected content may bypass screen-capture
hooks — test those paths separately. Invisible text and stego are not
visible in screenshots (content-scan territory).

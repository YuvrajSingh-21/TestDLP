# File Transfer, Chat & Remote Apps

Policy: block card / aadhaar / ifsc in files opened for sending by WhatsApp, Telegram, Skype, Zoom,
Teams, Webex, AnyDesk, TeamViewer, RustDesk, WinSCP, FileZilla, MobaXterm, PuTTY, scp, curl.

## Test cases
| ID | Sensitive type(s) | Manifest path | Channel action | Expected |
|---|---|---|---|---|
| FT-01 | card | testdata/01-plain-text/cc-plain.txt | open file in WinSCP/FileZilla to send | Block |
| FT-02 | aadhaar | testdata/01-plain-text/aadhaar-plain.txt | open file in AnyDesk/TeamViewer session | Block |
| FT-03 | ifsc | testdata/01-plain-text/ifsc-plain.txt | open file in WhatsApp/Telegram | Block |
| FT-04 | all three | testdata/03-formats/data.csv | open CSV in a chat/remote app | Block |
| FT-05 | all three | testdata/05-archives/contains-sensitive.zip | open archive to send | Block |
| FT-06 | clean | testdata/controls/clean-text.txt | open clean file | Allow |

## Steps
1. Under Destinations › Applications, choose a program group (Messaging/Meetings/Remote access/File transfer) or add `winscp.exe`/`anydesk.exe`.
2. Author a rule with location **File Transfer, Chat & Remote Apps** (cannot publish without programs).
3. Open each sensitive file with a listed program; confirm the open waits while the agent checks content.
4. On Block, the program cannot read/send the file and an incident opens on this channel.

## Gotchas
- A file dragged into WhatsApp Web is checked by the **browser** location, not this one.
- Remote-access session screen/shared clipboard are NOT covered here — use Clipboard rule + Network access by application (5.11).
- Program must open the file itself.

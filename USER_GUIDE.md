# Reticen8 DLP: Administrator and User Guide

| | |
|---|---|
| **Product** | Reticen8 DLP: Windows endpoint agent and the dlpX management console |
| **Document type** | Usage guide: deployment, configuration, daily operation |
| **Version** | 1.0 draft, for agent release 0.9.0 |
| **Date** | 2026-12-04 |
| **Status** | Pre-release |
| **Audience** | Tenant administrators, security engineers, SOC analysts, IT operations; section 9 is for end users |
| **Companion document** | `docs/PRODUCT_FEATURES.md`: what the product does and the release status of each feature |

> **Pre-release notice.** Some steps in this guide depend on features
> marked *Preview* in the feature specification. Where a step is affected
> by a known limitation, a **Limitation** box says so. Read section 14
> before planning a pilot.

---

## Contents

1. About this guide
2. Concepts
3. Getting started with the console
4. Deploying the endpoint agent
5. Creating and publishing policies (5.10 programs that send files, 5.11 network access by application)
6. Exact data match
7. Monitoring
8. Investigating incidents
9. What end users see
10. Administration
11. Reports and exports
12. Endpoint operations reference
13. Troubleshooting
14. Known limitations
- Appendix A: Role permission matrix
- Appendix B: Agent configuration reference
- Appendix C: Files and locations on the endpoint
- Appendix D: Policy channel reference

---

## 1. About this guide

### 1.1 Who should read which sections

| Role | Sections |
|---|---|
| Tenant administrator | 3, 4, 10, 11, 12, 13 |
| Security engineer (policy author) | 2, 5, 6, 9 |
| SOC analyst | 7, 8, 9 |
| IT operations | 4, 7.3, 12, 13 |
| End users (for awareness material) | 9 |

### 1.2 Conventions

- **Bold** text names an element of the console, such as **Incidents** or
  **Publish Policy**.
- `Monospace` text is a command, path, value or API route.
- *Console path* is written as **Section › Page**, for example
  **Devices › Enrollment Tokens**.
- A **Note** gives helpful context. A **Warning** marks something that can
  cause data loss or lock users out. A **Limitation** marks a pre-release
  gap.

---

## 2. Concepts

| Term | Meaning |
|---|---|
| **Organization (tenant)** | Your company's isolated workspace in the console. Users, devices, policies and incidents never cross organizations. |
| **Device** | A Windows computer with the agent installed and enrolled in your organization |
| **Policy** | A named, versioned set of rules. Policies are authored as drafts and take effect only when published. |
| **Rule** | Conditions (what data, where it is going, who, which application) plus an action (audit, block, warn, justify, quarantine) |
| **Sensitive information type (SIT)** | A built-in detector such as "Credit card number" or "Indian PAN" |
| **Generation** | Each publish builds one signed bundle of all published policies and gives it a new number. Devices report the generation they enforce. |
| **Incident (case)** | A record opened when a device blocks, quarantines, or a user justifies an action |
| **Test mode** | A rule that is evaluated and recorded but does not enforce |

**How a policy reaches a device**

```
Author draft ─▶ Validate ─▶ Simulate (what-if) ─▶ Publish (canary %) ─▶ Signed generation
                                                                          │
     Devices poll for policy ◀────────────────────────────────────────────┘
     ├─ accept: enforce it, report the generation
     └─ refuse: keep the previous one, report the reason (shown on the Devices page)
```

---

## 3. Getting started with the console

### 3.1 Create your organization

1. Open the console URL provided by your Reticen8 operator and choose
   **Sign up**.
2. Enter your organization name and your work email address.
   Free email domains (for example gmail.com) are not accepted. Your email
   domain becomes the organization's verified domain.
3. Open the verification link sent to your mailbox. The link works once.
4. Sign in. The first user is the organization's **Administrator**.

### 3.2 Sign in

- **Password.** Use your work email, or your organization identifier plus
  username. After repeated failures the account is locked for a period;
  an administrator can unlock it (section 10.1).
- **Single sign-on.** If your organization has SSO configured, choose
  **Continue with Single Sign-On** and enter your email. You are redirected to your
  identity provider.
- **Idle sign-out.** Sessions end after 30 minutes without activity. The
  login page tells you when this happened.

### 3.3 Find your way around

The left-hand navigation has four sections. You see only the pages your
role permits.

| Section | Page | Purpose |
|---|---|---|
| Monitor | **Overview** | Incident and event trends |
| | **Incidents** | Triage queue (section 8) |
| | **Activity & Analytics** | Every DLP event, behaviour analytics, SIEM format preview |
| | **Reports** | CSV exports |
| Protect | **Policies** | Policy Studio: author, test and publish (section 5) |
| | **Exact Data Match** | Record-based detection (section 6) |
| Devices | **Devices** | Inventory, health and policy sync (section 7.3) |
| | **Enrollment Tokens** | Tokens used to enroll new devices (section 4.3) |
| Settings | **Users & Roles** | Accounts, roles, SSO |
| | **User Groups** | Groups for policy scoping |
| | **Notifications** | Email, webhook, Slack and Teams alerts |

### 3.4 Recommended first-week plan

| Day | Activity |
|---|---|
| 1 | Configure SSO and invite the team with least-privilege roles (section 10) |
| 1 | Create an enrollment token; install the agent on 3–5 pilot devices (section 4) |
| 2 | Apply a compliance template in **test mode** (section 5.6) |
| 2–5 | Review the events in **Activity & Analytics**, tune false positives |
| 5 | Switch the tuned rules to enforcement with a 10% canary (section 5.5) |
| 6+ | Widen to 100%; start the triage routine (section 8) |

---

## 4. Deploying the endpoint agent

### 4.1 Requirements

| Item | Requirement |
|---|---|
| Operating system | Windows 11 x64 (Windows 10 22H2 is in preview) |
| Rights | Local administrator for installation |
| Disk | About 50 MB for the agent; up to the configured caps for queue, evidence and quarantine (Appendix C) |
| Network | HTTPS (TCP 443 or your server port) from the device to the dlpX server. The device must trust the server's certificate chain. |
| Browser | Microsoft Edge or Google Chrome for browser protection |
| Email | Classic Outlook (32- or 64-bit) for email protection. The new Outlook is not supported. |

> **Limitation L3/L4.** The release ships as a signed lab package, not yet
> as an MSI. Its binaries are test-signed, so Windows test signing must be
> on (`-EnableTestSigning`, one reboot). Do not deploy to production
> devices before the production-signed MSI is available.

### 4.2 Plan your deployment

1. **Pilot group.** Choose devices from IT and from one business unit.
   Include a laptop that roams off the corporate network.
2. **Coexistence.** List the antivirus and EDR products on the pilot
   devices and inform Reticen8 support. Compatibility testing with
   third-party filters is in progress (L8).
3. **Start in test mode.** Publish rules in test mode first, so the pilot
   sees no enforcement until you have tuned them.

### 4.3 Create an enrollment token

1. Go to **Devices › Enrollment Tokens** and choose **Create Token**.
2. Set the **lifetime** (1–720 hours; default 48) and whether the token is
   **single use**.
   - Use single-use tokens for individual installations.
   - Use a multi-use token with a short lifetime for a batch rollout.
3. Copy the token from the dialog. **It is shown only once.**
4. To stop a token being used, choose **Revoke** next to it. Devices that
   already enrolled with it keep working.

> **Warning.** Treat enrollment tokens as secrets. Anyone with a valid
> token can enroll a device into your organization.

### 4.4 Install the agent

On each device, in an elevated PowerShell:

```powershell
# 1. Install drivers, service, scanner, session agent, browser host and Outlook add-in
.\Install-R8LabPackage.ps1 -CertificatePath .\Reticen8Lab.cer -EnableTestSigning
# Reboot when asked (first install only, for test signing).

# 2. Point the agent at your server, give it the enrollment token,
#    and turn tamper protection on (the lab package ships with it off)
$envs = @(
  'R8_SERVER_URL=https://dlp.example.com',
  'R8_ENROLLMENT_TOKEN=<token from step 4.3>',
  'R8_TAMPER_PROTECTION=1'
)
Set-ItemProperty HKLM:\SYSTEM\CurrentControlSet\Services\R8EndpointSvc -Name Environment -Value $envs -Type MultiString

# 3. Restart the service to apply the configuration
Restart-Service R8EndpointSvc -Force
```

At start, the service enrolls with the token and stores its device
credentials (protected with DPAPI). Later starts use the stored
credentials. It then turns tamper protection on.

> **Warning.** Do steps 2 and 3 in this order. Once tamper protection is
> on, the service's registry key and the service itself are protected:
> later configuration changes need a maintenance window (section 4.6).

> **Note.** Reinstalling with the lab package clears the service's
> `Environment` value. The stored credentials keep the device enrolled, so
> you do not need a new token.

**Browser extension.** The installer registers the native host for Edge
and Chrome. Deploy the Reticen8 extension (ID
`dadajepaklmijoijfkgmdbddbjnoeefo`) with your browser management policy
(`ExtensionInstallForcelist`), so users cannot remove it. If a browser runs
without the extension for longer than the grace period (default 120 s),
the device reports a tamper event.

### 4.5 Verify the installation

| Check | How | Expected |
|---|---|---|
| Service running | `Get-Service R8EndpointSvc` | `Running` |
| Driver loaded | `fltmc filters` | `r8dlpfilter` listed |
| Protection state | `R8EndpointSvc.exe --status` (elevated) | Protection enabled; connected |
| Device in the console | **Devices** page | The device appears within 5 minutes, **Online** |
| Policy sync | **Devices** page, *Policy* column | **In sync** once a policy is published |

### 4.6 Upgrade and removal

Tamper protection blocks changes to the agent, including by local
administrators. Upgrades and removal need a **maintenance window**:

1. Obtain a maintenance token for the device. The token is signed by your
   organization's policy key, bound to the device, single use, and valid
   for at most 60 minutes.
2. On the device, elevated: `R8EndpointSvc.exe --maintenance token.json`.
3. Upgrade or uninstall (`Uninstall-R8LabPackage.ps1`).
4. End the window early with `R8EndpointSvc.exe --resume`. Otherwise
   protection returns by itself at expiry or at the next reboot.

> **Limitation L5.** The console cannot issue maintenance tokens yet.
> Contact Reticen8 support for a token.

---

## 5. Creating and publishing policies

Policies are authored in **Protect › Policies** (Policy Studio). It has
four areas: authoring, the SIT library, the compliance template catalog,
and the list of your organization's policies.

### 5.1 Author a policy

1. **Policy definition and severity.** Name the policy and give it a
   description and a severity (Critical, High, Medium, Low). The severity
   sets the severity of the incidents it opens.
2. **Locations.** Select the channels the rule applies to: USB and
   removable media, network shares, cloud sync folders, browser uploads
   and paste, generative-AI sites, email (Outlook), clipboard, print,
   screen capture, Remote Desktop drives, CD/DVD, Bluetooth, and **File
   Transfer, Chat & Remote Apps** (files opened by programs such as
   WhatsApp, AnyDesk or WinSCP: section 5.10). Appendix D describes each
   one.
3. **Sensitive information type and matching.** Choose what the rule
   detects:
   - a SIT from the library (**Browse SITs**);
   - **Instance count (at least)**: the minimum number of matches, for
     example 5 card numbers to target bulk leaks;
   - **Require a supporting keyword nearby**: the match counts only with
     a keyword within the chosen number of words.

   SITs marked *not enforceable on endpoints* cannot be added: their
   pattern needs features the agent's linear-time engine does not run.
4. **Enforcement action and user coaching.**

   | Action | Use when |
   |---|---|
   | Audit | You want visibility only |
   | Warn | The user may continue after a reminder |
   | Justify | The user may continue with a typed business reason. Set the minimum length and how long the approval lasts. |
   | Block | The action must never happen |
   | Quarantine | Block, and keep the file until an administrator decides |

   Write the **reason** as a sentence the user understands. It appears in
   the popup, for example "Customer card data may not leave the company on
   removable media."
5. **Test mode.** Turn it on to record without enforcing. Recommended for
   every new rule.

### 5.2 Validate

Policy Studio checks the rule against what the agent can enforce as you
edit, and again when you publish. A rule the agent cannot run is refused
with the reason, for example *"pattern is not supported"* or *"can never
match"* (two conflicting destinations). Nothing reaches devices until the
policy is valid.

### 5.3 Simulate before publishing

Choose **Run What-If Simulation**. The candidate policy is replayed
against recent events, and you see how many would now be blocked, warned
or audited. Use this to catch an over-broad rule before users do.

### 5.4 Publish

Choose **Publish Policy**. The server rebuilds and signs the bundle from
**all** published policies, so publishing one policy never removes the
others. The bundle gets a new generation number. Devices fetch it on
their next poll.

### 5.5 Roll out in phases

Under **Phased Rollout**, set a percentage below 100 to publish a canary
generation to that share of devices. Watch for rejections and incidents,
then widen to 100%, which makes it the active generation.

### 5.6 Use compliance templates

The template catalog has four packs: PCI DSS v4.0; HIPAA and HITECH; GDPR;
intellectual property and API secrets. Applying a template creates a
**draft** policy for review. Templates never deploy by themselves.

### 5.7 Versions, disable and rollback

- Every save creates an immutable version. You can restore an earlier
  version as a new draft.
- **Disable** stops a policy being enforced; it stays in the list.
- **Rollback** re-issues an earlier generation's content as a new
  generation. Use it when a publish causes problems across the fleet.

### 5.8 Handle rejections

If a device refuses a generation, it keeps enforcing its previous one and
reports why. The **Policies** page shows a banner with the number of
devices that refused and their reasons. **Devices** shows *Rejected* with
the reason for each device. Correct the policy and publish again.

### 5.9 Policy authoring good practice

- Start broad in test mode, narrow down, then enforce.
- Prefer Justify over Block for data with legitimate business uses. The
  justifications show you where the policy needs exceptions.
- Use instance counts and supporting keywords to reduce false positives
  for number-shaped data.
- Name policies after the business rule ("Card data: no removable media"),
  not the technology.

### 5.10 Control files sent with chat, remote access and file transfer programs

The **File Transfer, Chat & Remote Apps** location covers programs that
take a file and pass it on themselves: messaging (WhatsApp, Telegram,
Skype), meetings (Zoom, Teams, Webex), remote access (AnyDesk,
TeamViewer, RustDesk, Chrome Remote Desktop) and file transfer (WinSCP,
FileZilla, MobaXterm, PuTTY, scp, curl).

**1. Prepare the program lists.** Under **Destinations › Applications**,
choose **New group** and **Start from a template**. Four groups are
ready-made: *Messaging*, *Meetings*, *Remote access* and *File transfer*.
Add or remove programs by file name, path, publisher or file hash.

**2. Write the rule.** In **Protect › Policies**:

1. Under **Where**, select **File Transfer, Chat & Remote Apps**
   (in the *Devices & media* group).
2. Under **Narrow these channels › Which programs**, pick one or more
   application groups, or type a program name such as `winscp.exe`.
   This list applies to this location only; the policy's other locations
   are not narrowed by it.
3. Choose the information type and the action (Block, Justify, Warn,
   Audit), as for any rule.

A policy with this location cannot be published without programs: the
console says *"File transfer, chat & remote apps" needs the programs it
covers*. Every device must also run an agent that supports it; the
publish is refused while older agents would ignore the rule.

**What happens on the device.** When a listed program opens one of the
user's documents, the open waits while the agent checks the content:

| Rule action | Result |
|---|---|
| Block | The program cannot read the file, so it cannot send it. The user sees *Sending "file" with WhatsApp*, and an incident is opened on the *File transfer, chat or remote app* channel. |
| Justify / Warn | The user is asked (section 9.2). On **Continue** the program reads the file; for Justify the reason is sent and a *Justified* incident is opened. On **Cancel** the file is blocked. |
| Audit | The file goes; an incident records it. |

A clean file goes through without a message. Program files, Windows
folders and the program's own settings are not checked, only the user's
documents.

**Overrides.** When an override (**Protect › Overrides**) covers a policy
with this location, the new-override panel lists the programs that
policy names, so you can see which programs the override lets open the
files.

> **Limitation.** The program must open the file itself. A file dragged
> into WhatsApp Web or another web app is checked by the browser
> location instead. A remote-access session's screen and shared clipboard
> are not covered by this location: use section 5.11 to keep remote-access
> tools off the internet, and a Clipboard rule with an Applications scope
> for pastes into their windows.

### 5.11 Network access by application

**Devices › Endpoint settings › Network access by application** stops
chosen programs reaching the network, except for the places you allow.
Use it for remote-access tools (AnyDesk, TeamViewer), file transfer tools
that should reach only your own SFTP server, or chat apps that should not
reach outside servers. Other programs are not affected.

1. Choose **Add rule** and give it a name, for example *Remote access stays
   inside*.
2. **Programs:** select one or more application groups (section 5.10, step
   1). The card lists every program they cover. A program is covered
   wherever it is installed: `anydesk.exe` in Downloads is covered too.
3. **Addresses they may still reach:** one IP address or range per line,
   for example `10.1.2.3` or `10.8.0.0/16`. Leave it empty to allow none.
   Host names are not accepted.
4. Tick **Also the local network** to allow 10.x, 172.16–31.x, 192.168.x
   and link-local addresses (office LAN, home router).
5. Read the summary under the rule, for example *"anydesk.exe and
   teamviewer.exe may reach only this computer. Every other connection
   they make, in or out, is blocked."*, then **Save and send to devices**.

The card shows how many active devices can apply the rules. Devices with
an older agent ignore them until they are updated. Turn a rule **Off** to
pause it, or **Remove** it.

On the device, a covered program is blocked within about two seconds of
starting; connections it already has open are cut at that moment. The
program typically reports that it cannot connect. Loopback (the computer
itself) always stays allowed.

> **Limitation.** Blocked connections are written to the agent log, not
> raised as incidents. A program has up to two seconds of network access
> after it starts, before the rule covers it.

---

## 6. Exact data match

Exact data match (EDM) detects values from your own records, such as
customer account numbers and employee IDs, with no false positives from
look-alike numbers. Devices receive only salted hashes.

1. Go to **Protect › Exact Data Match** and choose **Define Sensitive Schema**.
2. Define the fields. Mark the **primary** field: the value that must
   appear. Set how many **secondary** fields must also match nearby, for
   example account number plus customer name.
3. Choose **Upload CSV** with an export of the records, then compile it.
   The record count and the index appear under **Compiled Hash Packages**.
4. Use the **Live Match Inspector** to paste sample text and confirm it
   matches.
5. Reference the EDM schema in a policy rule.

> **Note.** Keep the source CSV out of shared folders after compiling.
> The server stores only the hashed index.

---

## 7. Monitoring

### 7.1 Overview

**Monitor › Overview** shows open incidents, protected endpoints, the
policy sync rate, a violation summary by exfiltration channel, and the
most recent incidents.

### 7.2 Activity explorer

**Monitor › Activity & Analytics** lists every DLP event, including allowed
and audited ones, not only incidents.

- Filter by channel, outcome (blocked, audited, allowed), severity and
  time.
- Save a filter set as a named view, for example "USB blocks this week".
- Open an event for its process, host and destination context.

### 7.3 Devices

**Devices › Devices** shows every enrolled device.

| Column | Meaning |
|---|---|
| **Status** | *Online*: heard from within 15 minutes. *Silent*: no contact for 15 minutes or more. *Revoked*. |
| **Policy** | *In sync*: enforcing the current generation. *Behind (x of y)*. *Rejected n*: refused generation n, with the reason. *No policy yet*. |
| **Health** | *OK*, or items needing attention, such as fail-open counters, dropped events or a disconnected driver |
| **Agent / Operating system / Last seen** | From the device's inventory |

Use the filter tabs (**Online**, **Silent**, **Needs attention**,
**Policy behind**, **Policy rejected**, **Revoked**) for daily checks.
Select a device for its hardware, network addresses, driver state and raw
health counters.

**What to do about attention items**

| Item | Meaning | Action |
|---|---|---|
| `decisionTimeout`, `decisionError` | Some file operations were allowed because no decision came in time | Check device load; contact support if it persists |
| `failOpenResource` | Allowed under memory pressure | Check for low memory |
| `uncheckedDisconnected` | Operations while the service was disconnected from the driver | Check the service for restarts |
| `events dropped` | The local queue reached its cap before upload | Check connectivity to the server |
| `driver disconnected` | The service is not connected to the driver | Restart the service through a maintenance window; contact support |

**Revoke a device** (lost or retired): open it and choose **Revoke
device**. It can no longer fetch policy or send events. To return it,
enroll it again.

---

## 8. Investigating incidents

### 8.1 The queue

**Monitor › Incidents** opens on the **Open** tab: every incident not yet
resolved, closed or marked false positive. Each tab shows its count.

- **Search** by case number, user, device, file or rule.
- **Filter** by severity, channel, action, assignee (including
  *Unassigned*) and time range (24 hours to all time). The **Action**
  filter offers *Blocked*, *Quarantined*, *Justified by the user* and
  *Recorded only*.
- **Sort** by newest, oldest or highest severity.
- The list shows 50 incidents per page.

> **Note (L1).** Servers older than this release refuse agent events, so
> incidents from enrolled devices do not appear on them. Devices keep the
> events queued and send them once the server is updated.

### 8.2 Recommended triage workflow

```
New ─▶ Triaged ─▶ Investigating ─┬─▶ Resolved ─▶ Closed
                                  ├─▶ False positive  (tune the policy)
                                  └─▶ Escalated       (HR, legal, management)
```

1. **Daily:** filter *Unassigned* and *Critical/High*. Assign each incident
   (select rows, then **Assign to…** for several at once).
2. **Triage:** open the incident. Under **What happened** you see:
   - the policy and rule;
   - the data type detected and the action taken;
   - the user, device and application;
   - the file and destination.
3. **Investigate:** add notes as you work. Download evidence where
   available (section 8.4).
4. **Close out:** set the status. Use *False positive* honestly; those
   cases show where policies need tuning.

### 8.3 Review user justifications

Incidents where the user overrode a block show **The user overrode the
block with a justification** and the user's reason. To list them all, set
the **Action** filter to **Justified by the user**. The reason is also
kept as a note on the incident.

1. Write a review note. It is required and kept with the case.
2. Choose **Approve** (legitimate business need) or **Reject and
   escalate**.

### 8.4 Evidence

When a rule asks for evidence, the device keeps an encrypted copy of the
file. Users with the *evidence:read* permission can **Preview** (text or
hex) and **Download** it. Access is recorded.

> **Limitation L2.** Devices hold evidence until the server's evidence
> route is available.

### 8.5 Severity guidance

| Severity | Typical meaning | Target response |
|---|---|---|
| Critical | Blocked bulk leak of regulated data, or repeated attempts | Same business day |
| High | Blocked single leak of regulated data; rejected justification | 2 business days |
| Medium | Justified override; warn continued | Weekly review |
| Low | Audit-only matches | Trend review |

Adapt these targets to your incident response policy.

---

## 9. What end users see

Share this section with employees as part of DLP awareness.

### 9.1 Blocked action

A notification appears near the system tray. It says:

- what was stopped, for example *"Blocked: contains a card number"*, or
  for a file a program tried to send, *Sending "report.xlsx" with
  WhatsApp* or *Sending "report.xlsx" by Bluetooth*;
- the organization's reason;
- the program and the policy, in small print.

Repeated blocks are combined into one notification.

### 9.2 Warn and justify prompts

The action pauses and a dialog asks how to proceed.

- **Warn:** choose **Continue** to go ahead or **Cancel** to stop.
- **Justify:** type a business reason, at least the length shown, and
  choose **Continue**. Your reason is sent to the security team.
- If nobody answers, the action is refused after the timeout.
- The approval covers this file for a short time, so saving it again does
  not prompt again.
- When a chat, remote access or file transfer program opens a file, the
  program waits while you answer; the file is sent once you continue.
  The first check after the computer starts can take several seconds.

### 9.3 Browser

When an upload or paste is stopped, a banner on the web page names the
file, the site and the reason, for example *"Uploading card.txt to
example.com is not allowed."*

### 9.4 Email (classic Outlook)

When you choose **Send**, attachments and the message are checked. If the
message is blocked, a *Reticen8 Data Protection* message explains why. The
email is not sent and stays open, so you can remove the sensitive content.
For Warn and Justify the same dialog as in 9.2 appears.

### 9.5 Quarantined file

The file did not reach its destination. It is kept securely until the
security team releases or discards it. Contact your helpdesk with the
time and file name.

### 9.6 Frequently asked questions

| Question | Answer |
|---|---|
| Does Reticen8 read my files? | It checks content locally on your computer when a file leaves through a controlled channel. Matched content is not logged. |
| Why was a file blocked that is not sensitive? | Use Justify if offered, or report it to the helpdesk. False positives help tune the policy. |
| Why can AnyDesk (or another tool) not connect? | Your organization limits which servers that program may reach. Contact your helpdesk if you need it. |
| Can I turn it off? | No. The agent is protected against being stopped, including by administrators. |

---

## 10. Administration

### 10.1 Users and roles

**Settings › Users & Roles**

- **Invite** a user by email and choose a role (Appendix A). The
  invitation link works once.
- **Edit** a user's role or status. **Reset password** sends a single-use
  link. **Unlock** clears a lockout.
- **Remove** a user. Their audit history is kept.
- Give each person the least-privileged role that fits their job.

### 10.2 Single sign-on (OpenID Connect)

**Settings › Users & Roles › SSO**

1. In your identity provider (for example Okta or Microsoft Entra ID),
   register an OIDC web application. Use the redirect URL shown in the
   console.
2. In the console, enter the issuer URL, client ID and client secret,
   then **Test**.
3. Map IdP groups to Reticen8 roles, for example *DLP-Analysts* to SOC
   analyst.
4. Enable SSO. Keep one local administrator account for break-glass
   access.

### 10.3 Self-service join

Users with an email address in your verified domain can ask to join your
organization. Approve or reject requests under **Users & Roles**. Turn
the feature off or on in the join settings.

### 10.4 User groups

**Settings › User Groups** groups users for policy scoping.

### 10.5 Notifications

**Settings › Notifications**

1. **Email:** enable it, enter your SMTP server, port, credentials and
   sender address, and list the recipients.
2. **Webhook:** enable it and enter the URL. Choose the format: generic
   JSON, Slack or Microsoft Teams.
3. Set the **minimum severity** that alerts (default High).
4. Use **Test** to send a test alert. The delivery log shows each attempt.

### 10.6 Platform administration (service providers only)

Platform operators manage all tenants under **Platform Tenants**: they can
list tenants with their user, device and incident counts, and suspend or
reactivate a tenant. A suspended tenant's users and devices are refused
immediately.

---

## 11. Reports and exports

**Monitor › Reports** exports **Endpoint events** and **Cases** as CSV for
the last 24 hours, 7, 30 or 90 days. Use them for audit evidence and for
your own BI tools.

**SIEM.** **Activity & Analytics › SIEM** previews events as CEF
(ArcSight), LEEF (QRadar) or JSON (Splunk HEC, Elastic), so you can
prepare parsers. Continuous delivery to a SIEM is planned. Until then use
the CSV exports or the REST API (`GET /api/v2/analytics/export`).

---

## 12. Endpoint operations reference

Run these on the device in an elevated prompt, from the agent's install
folder.

| Command | Purpose |
|---|---|
| `R8EndpointSvc.exe --status` | Protection state, driver connection and tamper counters |
| `R8EndpointSvc.exe --incidents` | Incidents recorded locally |
| `R8EndpointSvc.exe --quarantine` | Files held in quarantine |
| `R8EndpointSvc.exe --quarantine-token <file>` | Apply a signed release or discard token |
| `R8EndpointSvc.exe --maintenance <file>` | Start a maintenance window with a signed token |
| `R8EndpointSvc.exe --resume` | End the maintenance window now |
| `R8EndpointSvc.exe --discovery` | Results of data-at-rest discovery |
| `R8EndpointSvc.exe --discover-now` | Run a discovery scan now and print a summary |

The health snapshot is at
`%ProgramData%\Reticen8\Health\R8EndpointHealth.json`. It holds the same
counters the heartbeat sends.

### 12.1 Collecting diagnostics for support

1. `R8EndpointSvc.exe --status > status.txt`
2. Copy `%ProgramData%\Reticen8\Health\R8EndpointHealth.json`.
3. Copy the service log, `C:\Temp\R8EndpointSvc.log` and
   `R8EndpointSvc.log.1` (limitation L6).
4. Note the device name, the time of the problem and the policy
   generation from the **Devices** page.

None of these files contain matched content.

---

## 13. Troubleshooting

| Symptom | Likely cause | Resolution |
|---|---|---|
| Device does not appear in **Devices** | Wrong `R8_SERVER_URL`; certificate not trusted; token expired, revoked or already used | Check the URL and the certificate chain on the device; issue a new token and restart the service |
| Device shows **Silent** | Device off or off network; proxy blocking HTTPS | Check connectivity to the server; the device catches up when it is back |
| Policy **Behind** for a long time | Device cannot reach the server; canary not including it | Check connectivity; check the rollout percentage |
| Policy **Rejected** | The device's agent version cannot enforce a rule | Read the reason; correct the rule or upgrade the agent |
| Publish refused with "not enforced by the endpoint" | The rule uses a condition the agent does not support | Change the condition (section 5.2) |
| Users get no popup | Session agent not running in that session | It restarts automatically; check the health file for agent restarts |
| Browser uploads not checked | Extension missing or disabled | Force-install the extension by browser policy; look for `EXTENSION_MISSING` events |
| Outlook messages not checked | New Outlook in use, or add-in disabled | Use classic Outlook; re-enable the add-in. A tamper event is raised when it is disabled. |
| Copy of a clean file feels slower | First scan of a file under a blocking content rule | Expected (about 0.2 s); later copies use the cache |
| Publish refused: *needs the programs it covers* | A rule uses File Transfer, Chat & Remote Apps without programs | Pick groups or programs under **Narrow these channels › Which programs** (section 5.10) |
| Publish refused: devices cannot enforce *Rules for files sent with an application* | Some devices run an older agent | Update those agents, or remove the location |
| A program in a network rule still connects | Device runs an older agent; the program is not in the chosen groups; the address is in the allowed list | Check the device count on the card; check the group's programs and the allowed addresses |
| Many false positives | Rule too broad | Add an instance count or a supporting keyword; narrow the locations |
| Cannot uninstall or stop the agent | Tamper protection | Use a maintenance window (section 4.6) |

---

## 14. Known limitations

These apply to release 0.9.0. Details and plans are in
`docs/PRODUCT_FEATURES.md`, section 14.

| # | Limitation |
|---|---|
| L1 | Resolved in this server release. Older servers refuse agent events; devices keep them queued until the server is updated. |
| L2 | The server does not yet accept evidence uploads from devices |
| L3 | Lab package installation only; no MSI or silent deployment |
| L4 | Test-signed binaries; Windows test signing required |
| L5 | Maintenance and quarantine tokens cannot be issued from the console |
| L6 | Agent log in `C:\Temp` |
| L7 | One rule per policy in Policy Studio |
| L8 | Not yet tested alongside third-party AV and EDR filters |
| L9 | Network access by application: blocked connections are not incidents; allowed destinations are IP addresses only, not host names; a program has up to 2 s of access after it starts |
| L10 | Warn and Justify content rules on files written to USB or other drives do not ask the user; the copy is allowed. They do ask for files sent with a program (section 5.10). |

---

## Appendix A: Role permission matrix

| Permission | Administrator | Security engineer | SOC analyst | Compliance auditor | Operator | Viewer |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Dashboard (`dashboard:read`) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Read policies (`policies:read`) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Edit policies (`policies:write`) | ✓ | ✓ | | | | |
| Publish policies (`policies:publish`) | ✓ | ✓ | | | | |
| EDM and IDM (`edm:manage`, `idm:manage`) | ✓ | ✓ | | | | |
| Read incidents (`cases:read`) | ✓ | ✓ | ✓ | ✓ | ✓ | |
| Work incidents (`cases:write`) | ✓ | | ✓ | | | |
| Evidence (`evidence:read`) | ✓ | | ✓ | | | |
| Read devices (`agents:read`) | ✓ | ✓ | | | ✓ | |
| Manage devices and tokens (`agents:write`) | ✓ | ✓ | | | | |
| Activity, reports, audit (`audit:read`) | ✓ | | | ✓ | ✓ | |
| Users (`users:read`, `users:write`) | ✓ | | | | | |
| Notifications (`settings:write`) | ✓ | | | | | |
| Organization settings (`organization:write`) | ✓ | | | | | |

Platform operators additionally hold `platform:*` permissions across
tenants.

## Appendix B: Agent configuration reference

Set as the service's `Environment` value
(`HKLM\SYSTEM\CurrentControlSet\Services\R8EndpointSvc`).

| Variable | Purpose | Default |
|---|---|---|
| `R8_SERVER_URL` | Base URL of the dlpX server | none (local policy only) |
| `R8_ENROLLMENT_TOKEN` | One-time token for the first enrollment | none |
| `R8_AGENT_VERSION` | Version reported in inventory | build version |
| `R8_TAMPER_PROTECTION` | `1` turns tamper protection on at start. Production builds have it on by default; the lab package has it off. | lab: off |
| `R8_UPLOAD_GZIP` | Set to `0` to disable compressed uploads | on |
| `R8_ALLOW_INSECURE_HTTP` | Allow `http://` servers. **Lab only.** | off |

Other `R8_*` variables in the agent are for development and lab testing.
Do not set them on production devices.

## Appendix C: Files and locations on the endpoint

All under `%ProgramData%\Reticen8` unless stated. Every location is
protected by the agent's tamper protection.

| Path | Contents |
|---|---|
| `device-credentials.bin` | Device credentials (DPAPI-encrypted) |
| `Queue\` | Durable event queue (encrypted) |
| `Audit\events.r8a` | Local audit log |
| `Health\R8EndpointHealth.json` | Health snapshot |
| `Quarantine\` | Quarantined files (encrypted) |
| `Evidence\` | Evidence copies sealed for the server |
| `Edm\`, `Fingerprints\` | EDM and fingerprint packages |
| `Discovery\` | Discovery index |
| `ChannelScan\` | Short-lived scan files for browser, clipboard and print content |
| `C:\Temp\R8EndpointSvc.log` | Service log (see L6) |

## Appendix D: Policy channel reference

| Policy Studio location | What it covers |
|---|---|
| USB / Removable Media | Copies to USB drives, SD cards and other removable volumes |
| Network Shares | Copies to UNC paths and mapped network drives |
| Cloud Sync Folders | Saves into OneDrive, Dropbox, Windows sync roots and configured paths |
| Browser Uploads & Paste | File uploads, drag and drop, and paste in Edge and Chrome |
| Generative AI Sites | Upload and paste to the configured AI domains |
| Email (Outlook) | Messages and attachments sent from classic Outlook |
| Clipboard Copy/Paste | Text pasted into another application |
| Virtual & Local Print | Jobs to any printer, including print-to-PDF |
| Screen Capture | Print Screen and screenshot tools |
| Remote Desktop Drives | Copies to drives redirected over RDP |
| CD / DVD Burning | Optical media and the Windows burn folder |
| Bluetooth Transfer | Files sent through the Windows Bluetooth wizard |
| File Transfer, Chat & Remote Apps | Files opened for sending by the programs chosen under **Which programs**: messaging, meetings, remote access and file transfer tools (section 5.10) |

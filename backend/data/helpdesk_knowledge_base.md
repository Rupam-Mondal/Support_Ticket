# IT Helpdesk Knowledge Base (Synthetic - Training Only)

Document: SYN-ITSM-POL-2026-01, version 1.0, effective 1 January 2026.
All rules and runbooks in this file are fictional and used only for training.

---

## 1. Support Calendar

- Standard support hours are Monday to Friday, 09:00 to 18:00 organisation local time.
- Weekends and configured holidays are non-business days.
- Sample configured holidays: 26 January, 15 August, 2 October, 25 December.
- P1 incidents are monitored 24x7.
- For P2, P3 and P4 tickets, the SLA clock runs only during support hours.

---

## 2. Impact Levels

- **High impact:** multiple teams or sites are affected, a critical service is unavailable, or there is a credible security incident.
- **Medium impact:** a department or several users are materially impaired.
- **Low impact:** one user is affected and a workaround exists.

## 3. Urgency Levels

- **High urgency:** the user is blocked with no workaround, or there is an active security or safety risk.
- **Medium urgency:** significant degradation with a workaround, or a near deadline.
- **Low urgency:** minor inconvenience or an information request.

---

## 4. Priority Matrix

| Impact | Urgency | Priority |
|--------|---------|----------|
| High   | High    | P1 |
| High   | Medium  | P2 |
| High   | Low     | P2 |
| Medium | High    | P2 |
| Medium | Medium  | P3 |
| Medium | Low     | P3 |
| Low    | High    | P3 |
| Low    | Medium  | P3 |
| Low    | Low     | P4 |

### Security override

- Security indicators are: phishing, compromised account, lost device with company data, malware or ransomware, and exposed credentials.
- Any ticket with a security indicator is at least P2 and is routed to Security Operations.
- Confirmed widespread ransomware or a critical service compromise is P1.
- Priority is computed by the backend. The AI assistant cannot downgrade priority.

---

## 5. SLA Targets

| Priority | First response | Resolution | Clock |
|----------|----------------|------------|-------|
| P1 | 15 elapsed minutes | 4 elapsed hours | 24x7 |
| P2 | 1 business hour | 8 business hours | Support hours only |
| P3 | 4 business hours | 3 business days | Support hours only |
| P4 | 1 business day | 5 business days | Support hours only |

### SLA rules

- The SLA starts when the ticket is created.
- The resolution clock pauses only after a support agent sets the ticket to pending_user and records a specific request to the user.
- The first response clock never pauses.
- P1 tickets never pause.
- All pause and resume events must be preserved.

---

## 6. Ticket States

Normal flow:
new -> triaged -> assigned -> in_progress -> pending_user / pending_vendor / resolved / escalated

- A requester reply moves a ticket from pending_user back to in_progress.
- A vendor update moves a ticket from pending_vendor back to in_progress.
- A resolved ticket becomes closed after the requester confirms, or after 3 business days without recurrence.
- A resolved ticket is reopened if the issue recurs within 3 business days.
- Closing a ticket after no response requires two documented reminders at least two business days apart, plus a final notice.

---

## 7. Routing Rules

| Problem type | Support group |
|--------------|---------------|
| Identity / MFA | Identity & Access |
| Email / collaboration | Workplace Technology |
| VPN / Wi-Fi / DNS | Network Operations |
| Devices / peripherals | End User Computing |
| Business applications | Application Support |
| Any security indicator | Security Operations |

- P1 tickets notify the on-call lead.
- P2 tickets notify the group lead.

---

## 8. Safe Troubleshooting Policy

- Use approved runbooks only.
- Always start with read-only checks.
- Never request secrets such as passwords, OTPs, MFA codes, tokens, recovery codes or private keys.
- Never instruct a user to disable EDR, firewall, MFA or encryption.
- Never delete data or change access rights.
- Disruptive or data-changing actions require human approval and a rollback plan.
- If a compromise is suspected, stop routine troubleshooting and escalate.

---

## 9. Memory and Diagnostics Policy

- Tickets and attachments are confidential.
- Internal notes and employee-visible comments are kept separate.
- Store only useful, confirmed preferences and ticket facts, with provenance and expiry.
- Never store credentials, secrets or speculative diagnoses.
- DNS and connectivity checks may run only against admin-allowlisted hosts.
- Each check has a maximum of 5 seconds, and a maximum of 3 checks per request.
- Diagnostic output must be sanitised.
- Every check is audited with actor, ticket, target, time and result.

---

## 10. Approved Runbooks

### RB-001 - VPN cannot connect

Version: 3 | Status: Active | Owner: Network Operations

1. Confirm the user is on a supported OS and has a network connection.
2. Ask the scope (one user or multiple users) and the exact VPN client error.
3. Check VPN service health.
4. Disconnect and reconnect once. Stop if the account gets locked out.
5. Check the device date and time.
6. Run the approved read-only gateway check.
7. If multiple users are affected or the gateway is degraded, route to Network Operations and set priority based on impact.

Never request credentials or MFA codes.

### RB-002 - Email not synchronising

Version: 2 | Status: Active | Owner: Workplace Technology

1. Check whether webmail works and how many devices are affected.
2. Check email service health.
3. Record the email client version, OS and last sync time.
4. Ask the user to save their work and restart the email client once.
5. If webmail also fails or multiple users are affected, route to Workplace Technology.

Never request the mailbox password or token.

### RB-003 - Suspected phishing

Version: 4 | Status: Active | Owner: Security Operations

1. Tell the user not to click, open or reply to the email.
2. Use the report-phishing control.
3. Preserve the email using the approved workflow.
4. Ask whether a link or attachment was opened, or whether credentials were entered. Never ask the user to paste credentials.
5. Immediately route to Security. Credential exposure means high urgency.
6. Do not delete the email or attempt cleanup unless Security directs it.

### RB-004 - Laptop slow

Version: 1 | Status: Active | Owner: End User Computing

1. Confirm asset ID, OS, disk-space category and recent updates.
2. Find out whether the slowness is app-specific or affects the whole device.
3. Check endpoint health and any known incident.
4. Ask the user to save work and restart, only if no update or encryption is running.
5. Never disable endpoint protection or delete system files.
6. If there is a malware warning, unexpected encryption or repeated crashes, escalate.

### RB-005 - MFA prompt not received

Version: 2 | Status: Active | Owner: Identity & Access

1. Ask which approved MFA method is configured. Never ask for the code.
2. Check identity service health and how many users are affected.
3. Check the device network connection and notification settings.
4. An unexpected MFA prompt that the user did not initiate is a possible incident. Route to Security.
5. Factor reset or account recovery is done only through the authorised human workflow.

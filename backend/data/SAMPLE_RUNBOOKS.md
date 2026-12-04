# Approved Synthetic Runbooks

## RB-001 — VPN cannot connect | v3 | Active | Network Operations
1 Confirm supported OS and network connection. 2 Ask scope (one user/multiple) and exact client error. 3 Check VPN service health. 4 Disconnect/reconnect once; stop if lockout. 5 Check device date/time. 6 Run approved read-only gateway check. 7 Multiple users/degraded gateway → Network Operations; priority per impact. Never request credentials/MFA codes.

## RB-002 — Email not synchronising | v2 | Active | Workplace Technology
1 Check whether webmail works and device scope. 2 Check email service health. 3 Record client version, OS and last sync. 4 Restart client once after saving work. 5 Webmail also fails/multiple users → Workplace Technology. Never request mailbox password/token.

## RB-003 — Suspected phishing | v4 | Active | Security Operations
1 Do not click/open/reply. 2 Use report-phishing control. 3 Preserve email via approved workflow. 4 Ask whether link/attachment opened or credentials entered; never ask them to paste credentials. 5 Immediately route Security; credential exposure = high urgency. 6 Do not delete email or attempt cleanup unless Security directs.

## RB-004 — Laptop slow | v1 | Active | End User Computing
1 Confirm asset ID, OS, disk-space category and recent updates. 2 Determine app-specific vs whole device. 3 Check endpoint health/known incident. 4 Save work and restart only if no update/encryption active. 5 Never disable endpoint protection/delete system files. 6 Malware warning/unexpected encryption/repeated crash → escalate.

## RB-005 — MFA prompt not received | v2 | Active | Identity & Access
1 Ask configured approved MFA method, never code. 2 Check identity service health/scope. 3 Check network and notifications. 4 Unexpected prompt not initiated by user = possible incident, route Security. 5 Factor reset/account recovery only via authorised human workflow.

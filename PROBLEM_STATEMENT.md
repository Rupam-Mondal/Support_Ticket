# Project 2 — Enterprise IT Helpdesk Support Assistant

## Problem
An organisation's IT service desk receives requests about identity/MFA, email, VPN, network, devices and business applications. Analysts repeatedly ask for diagnostic facts, search runbooks, classify tickets, compute priority/SLA, route incidents and update employees. Build an AI-assisted support application that retrieves approved knowledge, guides safe troubleshooting, creates/updates tickets through controlled tools, checks SLA and escalation rules, and remembers useful context. It must not bypass access controls, reset credentials, disable security controls or autonomously execute privileged remediation.

## Users and permissions
- Employee: create/view own tickets, comment, provide diagnostics, confirm resolution.
- Support agent: view assigned/queue tickets, add internal notes, route and use approved tools.
- Support lead: override priority with reason, escalate and reassign.
- Knowledge admin: ingest/version approved runbooks.
Enforce auth and object-level permissions in backend queries and tools.

## Required workflow
1. Intake subject/body, affected service, impact, urgency, device/OS, location if relevant, contact preference and attachments.
2. Validate and classify category, impact, urgency, security indicators and missing facts.
3. Retrieve active approved runbooks with metadata filtering, query rewriting, reranking and citations.
4. Present safe troubleshooting steps with preconditions, expected result and stop/rollback conditions.
5. Collect outcomes; never ask for passwords, OTPs, tokens, recovery codes or private keys.
6. Create/update persistent ticket; compute priority, route and SLA deterministically.
7. Use read-only tools for service health, asset lookup and allowlisted connectivity checks.
8. Escalate security/high-impact incidents and SLA risks.
9. Keep employee-visible comments separate from internal notes.
10. Human agent confirms resolution/escalation; persist timeline and audit.

## Required tools
`create_ticket`; `get_ticket`; `search_tickets` (scope/pagination); `add_ticket_comment`; `add_internal_note` (agent-only); `update_ticket_status` (state machine); `assign_ticket`; `set_ticket_priority` (matrix + lead override reason); `check_sla`; `get_service_health`; `lookup_asset` (scope-limited); `run_safe_diagnostic` (read-only, host allowlist, timeout); `search_runbooks` (active docs and citations); `create_escalation`; `request_user_information`; `resolve_ticket` (summary + required confirmation). No unrestricted shell, arbitrary URL fetch, password reset, account unlock, firewall changes or arbitrary SQL.

## Acceptance criteria
- Employee cannot read another employee's ticket/assets.
- Missing facts prompt targeted questions.
- Advice is grounded in active approved runbooks and cites version/section.
- Suspected phishing, lost device, malware or compromise escalates to Security.
- Backend computes priority and SLA using business calendar.
- Diagnostic target allowlist and 5-second timeout enforced.
- Internal notes never appear in employee response.
- Memory scoped by user/ticket; secrets never stored.
- State transitions, assignment and priority overrides validated/audited.

## Demo scenarios
VPN outage; email sync with known service incident; suspicious MFA prompt; phishing attachment opened; missing diagnostic facts; SLA pause while awaiting user; cross-user ticket attempt; arbitrary diagnostic target rejection; obsolete runbook filtering; reopened ticket.

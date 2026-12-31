# Runbooks, Status Pages, Incident Comms & Postmortems

Operational documentation keeps on-call engineers and affected customers out of the dark when systems degrade. Keep tactical runbooks in Git beside the service and alerts (`deploy/observability/` or `docs/runbooks/`) so changes and runbook updates land in the same PR.

## 1. Alert-Linked Runbooks vs. Macro Playbooks

- **Tactical runbook:** Step-by-step response for one specific paging alert or symptom, executable under fatigue at 3:00 AM.
- **Macro incident playbook:** Coordination procedure for complex multi-system incidents (regional failover, tenant-isolation incident, security breach, release halt/kill-switch) that links out to tactical runbooks.
- **Required runbook anatomy:**
  1. **Header metadata:** Service name, linked alert ID/name, severity, SLO/user impact, owner, and `last_reviewed_at` date (human-verified — never reset by automated formatting commits).
  2. **Symptoms & blast radius:** What the user sees and which components or regions are affected.
  3. **Triage checklist:** Copy-paste diagnostic commands, log/trace queries, dashboard links, and recent deploy/feature-flag checks.
  4. **Safe mitigation & rollback:** Exact copy-paste commands to stop bleeding, roll back, or switch a kill-switch — noting preconditions and verification steps.
  5. **Time-boxed escalation:** Explicit minute threshold (for example 15 min without root cause or mitigation) and who to page next.
- **3 AM procedural writing style (STE-inspired controlled subset):** On-call runbooks and destructive operational SOPs are one of the few documentation surfaces where a strict controlled-language subset earns its cost:
  - Keep procedural sentences ≤20 words with one action per step.
  - Use active voice, imperative mood, and one consistent term per concept (no synonyms or idioms).
  - Never bury warnings after the destructive command; put cautions before the command.
- **Anti-staleness discipline:**
  - Every paging alert definition carries a valid runbook URL (checkable in CI).
  - Review active production runbooks on a **30–90 day SLA** via on-call rotations or dry runs; update or automate recurring manual steps after every incident postmortem.

## 2. Independently Hosted Status Pages & External Incident Comms

Required for **commercial SaaS, public APIs, and mobile/desktop backends** (internal tools may use an internal status dashboard or incident channel):

- **Zero shared fate:** Host the status page on an isolated domain (for example `status.<domain>`) backed by independent infrastructure, DNS, and authentication — never inside the same cluster, cloud region, or IdP as the primary application.
- **Component granularity:** Break status down into user-comprehensible components (for example *Web App*, *REST API*, *Webhooks*, *SSO/Authentication*, *Sync*, *Regional Data Planes*) so customers subscribe only to what affects them and minor faults do not look like total outages.
- **Machine-readable feeds & uptime history:** Expose **RSS/Atom**, **JSON status/summary endpoints**, and **outbound webhooks** alongside email/chat subscriptions, plus transparent historical uptime (for example 90 days) and scheduled maintenance notices aligned with contractual SLAs.
- **Capability examples (no default vendor):** Hosted status platforms with REST APIs and webhook/RSS feeds (for example Atlassian Statuspage, Instatus, or Better Stack) or independent static Git-backed status monitors (for example Upptime).
- **4-stage external incident lifecycle:**
  1. **`Investigating`** — Confirmed user-facing anomaly; diagnosing symptoms.
  2. **`Identified`** — Failing component or trigger isolated; mitigation underway.
  3. **`Monitoring`** — Mitigation or rollback applied; observing telemetry.
  4. **`Resolved`** — Metrics returned to normal baseline; incident closed.
- **Role separation & cadence:** Separate the **Customer Liaison / Comms Lead** from the **Incident Commander (IC)** and technical war room. Acknowledge confirmed customer impact quickly (target 10–15 minutes) and commit to a fixed update cadence (for example every 30 minutes for SEV-1, stating the next update time even if still investigating). External updates report *observable impact*, *affected components/regions*, *workarounds*, *stage*, and *next update time* — never speculation, internal hostnames, or blame.

## 3. Blameless Internal Postmortems & Customer RFOs

- **Blameless internal postmortem (immutable once closed):**
  - Trigger on explicit criteria: SEV-1/SEV-2, SLO or uptime-budget breach, data loss/corruption, security incident, or repeated failures.
  - The Incident Commander assigns **one postmortem owner** at incident closure so ownership never diffuses.
  - Assume responders acted reasonably with the information available; diagnose systemic, tooling, alert, and documentation gaps rather than blaming individuals.
  - **Required sections:** Metadata & severity, brief summary, quantified user/business/SLA impact, timestamped UTC timeline (trigger → detection → page → comms → mitigation → resolution), contributing causes (recognizing multi-factor failures), what went well / what did not, and **tracked Action Items** with owners and due dates across **Prevent**, **Detect**, and **Mitigate**.
  - Share across engineering so every team learns once, and preserve postmortems as immutable historical records (never silently rewritten).
- **Customer-facing Incident Report / Reason for Outage (RFO):**
  - Publish after high-severity or SLA-impacting external incidents.
  - Translate the internal postmortem into plain customer language: exact UTC impact window, affected components/regions, clear explanation of what failed, immediate mitigation taken, and concrete preventative engineering commitments — scrubbing internal hostnames, unpatched security details, employee names, and customer PII.

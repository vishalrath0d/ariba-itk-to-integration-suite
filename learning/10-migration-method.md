# Migration method

1. **Inventory** every job: crontab and Task Scheduler, option files, DB Connector queries, manual runs, who reads the logs and mails. (`make assess`)
2. **Classify** each: retire, managed gateway, ITK on BTP, custom.
3. **Design** connectivity, security, naming, errors, monitoring.
4. **Build and test**, including negative and volume tests.
5. **Parallel run** against a **test realm** and compare (`make reconcile`). Never double-load production.
6. **Cut over** in waves, low risk first: freeze changes, disable the old job, enable the flow, verify in Ariba.
7. **Rollback:** disable the flow, re-enable the job, reload. Keep the old server until a full cycle (including weekly and month-end) passes.
8. **Hypercare** and handover.

Hidden traps: undocumented scripts around the tool, file encoding, delimiters and date formats, certificate-based auth, firewall rules, full-load deactivation, schedules that depend on each other, notification emails people rely on.

See [../docs/migration/cutover-runbook.md](../docs/migration/cutover-runbook.md).

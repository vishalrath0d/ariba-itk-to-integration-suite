# Cutover and rollback (per interface)

**Entry criteria:** all test cases pass; two reconciled parallel cycles in a test realm; credentials and certificates valid beyond the next 90 days; alert owner named; Ariba and ERP contacts available.

| When | Step | Check |
|---|---|---|
| T-5 days | Freeze changes to extracts and option files | agreed |
| T-1 day | Export last legacy files and logs as baseline | stored |
| T | Disable the cron entry (comment out, do not delete) | `crontab -l` |
| T | Start the flow; run once | message COMPLETED |
| T+20 min | Check the import task and row counts in Ariba | counts match baseline |
| T+1 day, T+1 week | Review failures, weekly full load | signed off |

**Rollback trigger:** wrong or deactivated records, or two consecutive failed runs.
**Rollback:** undeploy or stop the flow → restore the cron entry → reload the last good full file → record the cause.
**Decommission** the ITK server only after a month-end cycle, then revoke its credentials.

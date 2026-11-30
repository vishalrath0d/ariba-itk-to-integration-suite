# Local version of the hardened upload (Apache Camel)

**This is not SAP Cloud Integration.** It runs the same design on Apache Camel, the open-source engine
Cloud Integration is built on, so it can be exercised while SAP trials are offline.

```bash
make camel-e2e    # build, start, and check six behaviours
make camel-logs
```

| iFlow step | Here |
|---|---|
| SFTP sender, delete on success | `camel-ftp`, `delete=true`, `readLock=changed`, host key verified |
| Groovy scripts | the **same files** from `integration/groovy`, with stand-ins for SAP classes (`CpiScript.java`) |
| Idempotent Process Call | `idempotentConsumer` + file repository |
| HTTP receiver | `camel-http` multipart post |
| Exception subprocess | `onException`: permanent → `logdir`; transient → retry, file stays |
| Monitoring | Micrometer metrics on `:9876/observe/metrics`, in Grafana |

## What differs from Cloud Integration
No web modeller, no tenant security material (secrets come from the environment), no message processing
log, and different retry mechanics. The idempotency store is a local file.

## Three bugs found while building it
1. The HTTP library retried 503 by itself, on top of the route's retry. A test passed for the wrong reason.
2. The caught exception was not passed to the error script, so an outage was labelled PERMANENT.
3. By design risk, covered by a test: a failed upload must not be remembered as "already processed".
   **Check the same in the real tenant** for Idempotent Process Call.

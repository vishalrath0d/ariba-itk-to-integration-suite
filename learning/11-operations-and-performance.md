# Operations and performance

- **Monitor > Message Processing:** status COMPLETED, FAILED, RETRY, ESCALATED, PROCESSING. Log level *Trace* is temporary and expensive, and exposes payloads.
- Debug order: message log error → which step → payload before it → adapter settings → connectivity test → receiver's logs.
- Also: Manage Integration Content (is it deployed and started?), security material, certificates, data stores, queues, locks.
- API: OData `MessageProcessingLogs` (used by `observability/cpi-exporter`).
- Performance: stream and split, avoid large XPath and String conversion, tune timeouts and polling, watch parallel processing against receiver limits.

Practise: `make up`, open Grafana, cause rejects with a wrong secret, watch the alert in Prometheus.

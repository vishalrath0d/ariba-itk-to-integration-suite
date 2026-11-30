# Errors, retries, idempotency

1. **Classify:** transient (network, 5xx, 429) vs permanent (4xx, validation). Retry only transient.
2. **Handle:** exception subprocess; Error End keeps the message FAILED; a normal End marks it completed, so alert yourself.
3. **Retry:** sender redelivery (SFTP leaves the file), JMS queue with backoff and dead letter, or Data Store with a timer flow.
4. **Idempotency:** retries cause duplicates. Idempotent Process Call or a data store keyed on a business or content ID.
5. **Alert and trace:** `SAP_ApplicationID`, `SAP_Sender`, custom headers.

Ariba specifics from the toolkit guide: 200 means accepted, **not** processed; check the import task in Ariba. It advises waiting 10-20 minutes before the next event. A **full load deactivates** records missing from the file.

Try it: `curl -X POST 'localhost:8085/_admin/faults?count=5'; make legacy-run` and read the log under `legacy-itk/data/.../logs`.
Ask yourself: what if the call succeeds but the response is lost?

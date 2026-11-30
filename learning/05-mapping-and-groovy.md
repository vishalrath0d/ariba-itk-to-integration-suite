# Mapping and Groovy

Choose: **message mapping** (graphical, readable) → **XSLT** (complex XML, reuse) → **Groovy** (what the others cannot do). **Value mapping** for code lookups.

Script shape: `def Message processData(Message message)`; read `message.getBody(Class)`, `getProperty`, `getHeaders`; write `setBody`, `setProperty`, `setHeader`.
Secrets: `SecureStoreService.getUserCredential(alias)`, never constants.
Logging: `messageLogFactory.getMessageLog(message)`; custom header properties are searchable; never log secrets or personal data.

Read: `integration/groovy/*.groovy`. Run: `make test-groovy`.
Exercise: add a rule to `ValidateBatch` rejecting files over 10,000 rows, with a test.
Ask yourself: why is the idempotency key built from file contents and not the ZIP bytes?

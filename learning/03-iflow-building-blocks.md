# iFlow building blocks

An iFlow: **sender → adapter → steps → adapter → receiver**. It runs on Apache Camel.

- **Message:** body + headers + attachments. **Exchange properties** live only inside the flow. Prefer properties; headers can be sent to receivers.
- **Content Modifier:** set headers, properties, body. Expressions: `${header.x}`, `${property.y}`, `${in.body}`.
- **Router:** XPath or non-XML (Camel simple) conditions, always a default route.
- **Splitter / Gather / Aggregator / Multicast**.
- **Request Reply** (needs the response), **Send** (does not), **Content Enricher**, **Poll Enrich**.
- **Process Direct:** call another flow in the same tenant. **Local Integration Process:** a subroutine.
- **Externalized parameters** `{{name}}`: anything that differs between tenants.
- Large payloads: stream, split, avoid converting to String, watch memory in Groovy.

Exercise: draw `nimbus_upload_hardened` from memory ([build sheet](../integration/build-sheets/upload-hardened.md)) and say why each step is where it is.
Ask yourself: header vs property? What happens to the message when a step throws?

# Patterns and protocols

| Pattern | Use | Watch |
|---|---|---|
| Synchronous request-reply | caller needs the answer | timeouts cascade |
| Asynchronous fire-and-forget | decoupling | need monitoring and retry |
| File / batch | master data, high volume | partial loads, ordering |
| Publish-subscribe | many consumers | duplicates |
| Content-based router, splitter, aggregator, content enricher | shaping flows | memory on large payloads |

- **HTTP:** 2xx ok, 4xx your fault (do not retry, except 408 and 429), 5xx their fault (retry with backoff). Idempotent: GET, PUT, DELETE.
- **multipart/form-data:** how the toolkit sends a file with its fields. See `legacy-itk/bin/aribafiletransfer.sh`.
- **SOAP:** XML envelope, header and body, described by WSDL. SAP's BTP toolkit flow wraps the upload in one.
- **XML:** XPath selects, XSLT transforms, XSD validates.
- **OData:** REST with `$filter`, `$select`, `$expand`, `$top`, `$skip`, CSRF token for writes.
- **Auth:** basic, client certificate (mTLS), OAuth 2.0 client credentials, API key.

Exercise: run `make legacy-run` with `curl -v` added and read the request. Compare with the SOAP wrapper in SAP's flow.
Ask yourself: when would you use async instead of sync? What does a 429 require of you?

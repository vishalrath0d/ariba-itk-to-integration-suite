# Adapters

| Adapter | Direction | Key settings | Typical failure |
|---|---|---|---|
| SFTP | poll (sender) / write | host, directory, auth, known hosts, schedule, post-processing | unknown host key, permissions |
| HTTPS (sender) | inbound | path, role or client certificate, CSRF | 401/403 missing role |
| HTTP (receiver) | outbound | address, method, auth, timeout, proxy type | 5xx, timeout, certificate not trusted |
| SOAP | both | WSDL, WS-Security | faults, namespaces |
| OData | mostly receiver | service URL, query, paging | page limits |
| IDoc | both (SOAP-based) | address, auth | ERP-side port or partner profile |
| Mail | send | SMTP server, credential | relay refused |
| JMS | queue | queue name, retry, dead letter | quota; check availability on your plan |
| ProcessDirect | internal | address | duplicate address |

**Proxy type On-Premise** sends traffic through Cloud Connector, chosen by **Location ID**.

Exercise: lab 1. Ask yourself: why does the SFTP sender delete or move files, and what breaks if neither?

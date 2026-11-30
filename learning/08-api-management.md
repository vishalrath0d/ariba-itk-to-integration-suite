# API Management

Objects: **API provider** (backend) → **API proxy** (ProxyEndpoint faces the client, TargetEndpoint the backend) → **product** → **application** (keys) → **Developer Hub**.
Policy flow: PreFlow, conditional flows, PostFlow, on request and response; fault rules for errors.

| Need | Policy |
|---|---|
| Identify the app | Verify API Key, OAuth v2.0 |
| Business limit per consumer | Quota |
| Smooth bursts | Spike Arrest |
| Block hostile payloads | JSON/XML Threat Protection |
| Reshape | Assign Message, XML to JSON |
| Reuse a token or response | Cache policies |

API Management vs Cloud Integration: APIM governs access; CI does mapping and orchestration.
Practise with [../api-management](../api-management/README.md).
Ask yourself: quota vs spike arrest? Why remove the client's key before calling the backend?

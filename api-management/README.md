# API Management

Not yet tested in a tenant.

Scenario: partners submit orders to the IDoc/order flow through a managed API, not to the flow URL.

1. **Configure > APIs > API Providers:** your Cloud Integration runtime host, OAuth client credentials from an `integration-flow` service key.
2. **Create API proxy** over the flow's HTTPS endpoint, base path `/nimbus/orders`.
3. **Policy editor**, ProxyEndpoint PreFlow, in this order: spike arrest, verify API key, quota, JSON threat protection (JSON bodies only), remove the key header. Add OAuth to the backend on TargetEndpoint.
4. **Product** with the proxy; publish. In **Developer Hub** create an application and copy its key.
5. Test: no key → 401; valid key → 200; burst → 429; over quota → 429; deeply nested JSON → rejected.

Docs: [API Management tutorial](https://developers.sap.com/tutorials/cp-starter-isuite-api-management),
[SAP-docs](https://github.com/SAP-docs/btp-integration-suite).

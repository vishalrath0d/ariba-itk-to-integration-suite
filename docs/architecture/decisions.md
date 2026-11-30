# Decision records

## 1. Target for batch interfaces: custom hardened flow beside SAP's package
**Context:** SAP's ITK-on-BTP package covers upload and download. We also need content validation, duplicate protection and error classes. **Decision:** run the standard package as the baseline and build the hardened flow where those matter. **Cost:** we own the custom flow. Managed gateway is preferred where an SAP ERP and standard documents are involved; our files come from custom extracts.

## 2. Wire format: documented multipart form post
**Context:** SAP's 2017 guide documents it; SAP's BTP package uses a SOAP envelope. **Decision:** multipart in the hardened flow. **Verify** against a real test realm before relying on it.

## 3. Connectivity through Cloud Connector
No public endpoint for SFTP or the stand-in. Mirrors a real on-premise landscape.

## 4. Delivery with FlashPipe
Lighter than SAP's CI/CD actions for one tenant. Enterprises may require Cloud Transport Management.

## 6. Camel while no tenant is available
Run the hardened design on Apache Camel and reuse the Groovy files. It proves behaviour, not Cloud Integration configuration.

## 5. Stand-in instead of Ariba
No free buyer realm exists that we could find. `ARIBA_BASE_URL` switches to a real one.

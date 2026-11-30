# ERP and IDoc basics

- **ECC** (older) and **S/4HANA**. Interfaces: IDoc, BAPI/RFC, SOAP, OData, files.
- **IDoc:** control record, data segments, status records. Types like ORDERS05, MATMAS05, CREMAS05.
- Outbound setup: logical system (BD54), RFC or HTTP destination (SM59), port (WE21), partner profile (WE20). Monitor WE02/WE05, test WE19, reprocess BD87.
- **S/4HANA Cloud** favours released OData and SOAP APIs and events (Clean Core).

This project does not include an ERP system, so these transactions are listed for reference only.
Exercise: [S/4 sandbox flow](../integration/build-sheets/s4-supplier-sync.md).

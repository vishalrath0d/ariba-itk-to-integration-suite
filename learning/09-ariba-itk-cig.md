# Ariba, ITK and the replacement options

- **Ariba** is cloud procurement. A **realm** is a customer site. Batch events (for example *Import Batch Data*) load a ZIP of CSVs.
- **ITK:** Java command-line tool (`aribafiletransfer.sh optionsFile`) with option files, `InDir`, `OutDir`, `logs`, scheduled by cron or Task Scheduler; shared secret or certificate; also a DB Connector. Underneath: an HTML multipart form post to `/Buyer/fileupload?realm=…` or `/Sourcing/...`. Source: [SAP's 2017 toolkit guide](https://support.ariba.com/item/download?item_id=174385&locale=en).
- **ITK on Integration Suite:** SAP's package of upload and download flows (SFTP + HTTPS + mail).
- **Managed gateway (formerly CIG):** SAP-managed Ariba integration with ERP add-ons.

| Situation | Usual choice |
|---|---|
| SAP ECC or S/4HANA, standard documents | Managed gateway |
| Existing CSV files, non-SAP or custom extracts | ITK on Integration Suite |
| Custom validation, enrichment, third-party routing | Custom iFlow |

This table is a rule of thumb from public material, not an SAP statement. Verify per project.
Also know: cXML (POs and invoices over SAP Business Network), Ariba REST APIs (OAuth + application key).

Courses: [managed gateway introduction](https://learning.sap.com/courses/introduction-to-sap-integration-suite-managed-gateway-for-spend-management-and-sap-business-network).
Ask yourself: why do companies end up with more than one of these at once?

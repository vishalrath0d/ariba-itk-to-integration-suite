# Build sheet: nimbus_s4_supplier_sync (real S/4HANA sandbox data)

Timer start → Request Reply (HTTP GET
`https://sandbox.api.sap.com/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_Supplier?$top=50&$format=json`,
header `APIKey` from secure parameter `NIMBUS_HUB_KEY`) → JSON to CSV mapping
(`Supplier`→`SupplierID`, `SupplierName`→`Name`) → ZIP as `SupplierOrganization.csv` → the same
multipart post as the hardened upload (reuse via ProcessDirect).

Learn: OData query options and paging (`$top`, `$skip`), API key handling, mapping, splitter and gather.
`Country` is not on this entity; join the business partner address or leave it out and record the gap.

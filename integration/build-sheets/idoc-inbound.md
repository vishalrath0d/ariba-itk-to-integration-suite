# Build sheet: nimbus_idoc_orders_inbound (Should)

HTTPS or IDoc sender → XPath on `E1EDK01/BELNR` set as `SAP_ApplicationID` → XSLT or message mapping
ORDERS05 to JSON → HTTP to the stand-in (add an endpoint) → exception subprocess.

Without an ERP, post sample IDoc XML to an HTTPS sender with Postman; state that wherever the result is shown.
Sample patterns: [SAP IDoc routing recipe](https://github.com/SAP/apibusinesshub-integration-recipes/tree/master/Recipes/for/patternidocrecipientdynamicroutingofidoc).

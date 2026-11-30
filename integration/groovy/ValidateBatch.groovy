import com.sap.gateway.ip.core.customdev.util.Message
import java.security.MessageDigest
import java.util.zip.ZipInputStream

// Rejects a bad batch before anything is sent to Ariba, and derives the idempotency key.
// Input: ZIP bytes. Sets: property idempotencyKey, headers SAP_ApplicationID and SAP_Sender.
def Message processData(Message message) {
    def known = ['commoditycode.csv', 'classificationcodemap.csv', 'customshareduser.csv',
                 'currencyconversionrate.csv', 'departments.csv', 'regions.csv', 'unitsofmeasure.csv',
                 'products.csv', 'supplierorganization.csv', 'supplierorganizationorganizationidpart.csv']
    byte[] body = message.getBody(byte[].class)
    def contents = new TreeMap<String, byte[]>()
    def zip = new ZipInputStream(new ByteArrayInputStream(body))
    for (def entry = zip.nextEntry; entry != null; entry = zip.nextEntry) {
        if (!known.contains(entry.name.toLowerCase())) {
            throw new IllegalArgumentException("Unknown file in batch: ${entry.name}")
        }
        contents[entry.name] = zip.readAllBytes()
    }
    if (contents.isEmpty()) {
        throw new IllegalArgumentException('Batch is not a ZIP or is empty')
    }
    def digest = MessageDigest.getInstance('SHA-256')
    contents.each { name, bytes ->
        def lines = new String(bytes, 'UTF-8').readLines().findAll { it.trim() }
        if (lines.size() < 2) {
            throw new IllegalArgumentException("No data rows in ${name}")
        }
        digest.update(name.getBytes('UTF-8'))
        digest.update(bytes)
    }
    // Key depends on file contents, not ZIP timestamps, so a re-zipped duplicate is still caught.
    String key = digest.digest().encodeHex().toString()
    message.setProperty('idempotencyKey', key)
    message.setHeader('SAP_ApplicationID', contents.keySet().join(','))
    message.setHeader('SAP_Sender', 'NimbusERP')
    message.setBody(body)
    return message
}

import com.sap.gateway.ip.core.customdev.util.Message
import com.sap.it.api.ITApiFactory
import com.sap.it.api.securestore.SecureStoreService

// Builds the documented toolkit form post. Properties: sharedSecretAlias, aribaEvent, fullLoad.
def Message processData(Message message) {
    def alias = message.getProperty('sharedSecretAlias')
    def credential = ITApiFactory.getService(SecureStoreService.class, null).getUserCredential(alias)
    if (credential == null) {
        throw new IllegalStateException("Security material not found: ${alias}")
    }
    String boundary = 'nimbus' + UUID.randomUUID().toString().replace('-', '')
    def out = new ByteArrayOutputStream()
    def write = { String s -> out.write(s.getBytes('UTF-8')) }
    def field = { String name, String value ->
        write("--${boundary}\r\nContent-Disposition: form-data; name=\"${name}\"\r\n\r\n${value}\r\n")
    }
    field('sharedsecret', new String(credential.password))
    field('event', message.getProperty('aribaEvent') as String)
    field('fullload', (message.getProperty('fullLoad') ?: 'false') as String)
    field('clienttype', (message.getProperty('clientType') ?: 'BTP') as String)
    field('clientinfo', 'nimbus hardened upload')
    field('clientversion', '1.0')
    write("--${boundary}\r\nContent-Disposition: form-data; name=\"content\"; filename=\"batch.zip\"\r\n" +
          "Content-Type: application/octet-stream\r\n\r\n")
    out.write(message.getBody(byte[].class))
    write("\r\n--${boundary}--\r\n")
    // The body now holds the secret: never log the payload after this step.
    message.setHeader('Content-Type', "multipart/form-data; boundary=${boundary}".toString())
    message.setBody(out.toByteArray())
    return message
}

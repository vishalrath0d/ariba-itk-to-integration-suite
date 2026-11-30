import com.sap.gateway.ip.core.customdev.util.Message
import com.sap.it.api.ITApiFactory
import com.sap.it.api.securestore.SecureStoreService
import java.util.zip.ZipEntry
import java.util.zip.ZipOutputStream

def load = { String name ->
    def binding = new Binding([messageLogFactory: null])
    new GroovyShell(this.class.classLoader, binding).parse(new File("integration/groovy/${name}.groovy"))
}
def zipOf = { Map files ->
    def out = new ByteArrayOutputStream()
    new ZipOutputStream(out).withCloseable { z ->
        files.each { n, c -> z.putNextEntry(new ZipEntry(n)); z.write(c.bytes); z.closeEntry() }
    }
    out.toByteArray()
}
def fails = { Closure c -> try { c(); return false } catch (IllegalArgumentException ignored) { return true } }

def validate = load('ValidateBatch')
def good = new Message(body: zipOf(['Departments.csv': 'Id,Name\nD1,Finance\n']))
validate.processData(good)
assert good.getProperty('idempotencyKey').size() == 64
assert good.getHeaders().SAP_ApplicationID == 'Departments.csv'
def again = new Message(body: zipOf(['Departments.csv': 'Id,Name\nD1,Finance\n']))
validate.processData(again)
assert again.getProperty('idempotencyKey') == good.getProperty('idempotencyKey')
assert fails { validate.processData(new Message(body: zipOf(['Evil.csv': 'a\nb\n']))) }
assert fails { validate.processData(new Message(body: zipOf(['Departments.csv': 'Id,Name\n']))) }
assert fails { validate.processData(new Message(body: 'not a zip'.bytes)) }

ITApiFactory.service = [getUserCredential: { alias -> [password: 'top-secret'.toCharArray()] }] as SecureStoreService
def post = new Message(body: zipOf(['Departments.csv': 'Id,Name\nD1,Finance\n']), props: [sharedSecretAlias: 'a', aribaEvent: 'Import Batch Data'])
load('BuildMultipart').processData(post)
def text = new String(post.getBody(byte[].class) as byte[], 'ISO-8859-1')
assert post.getHeaders()['Content-Type'].startsWith('multipart/form-data; boundary=')
assert text.contains('name="sharedsecret"\r\n\r\ntop-secret') && text.contains('Import Batch Data')

class HttpFailure extends RuntimeException { int statusCode; int getStatusCode() { statusCode } }
def classify = load('ClassifyError')
[(503): 'TRANSIENT', (401): 'PERMANENT'].each { code, expected ->
    def m = new Message(props: [CamelExceptionCaught: new HttpFailure(statusCode: code)])
    classify.processData(m)
    assert m.getProperty('errorCategory') == expected
}
println 'groovy tests: OK'

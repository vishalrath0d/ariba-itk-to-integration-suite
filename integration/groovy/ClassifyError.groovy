import com.sap.gateway.ip.core.customdev.util.Message

// Exception subprocess step. 5xx and network errors are retryable; 4xx and validation are not.
def Message processData(Message message) {
    def error = message.getProperty('CamelExceptionCaught')
    Integer status = null
    if (error != null && error.metaClass.respondsTo(error, 'getStatusCode')) {
        status = error.getStatusCode()
    }
    boolean network = error instanceof IOException
    boolean retryable = network || (status != null && status >= 500)
    String category = retryable ? 'TRANSIENT' : 'PERMANENT'
    message.setProperty('errorCategory', category)
    message.setProperty('errorStatus', status == null ? 'n/a' : status.toString())
    String text = "${category} status=${status ?: 'n/a'} files=${message.getHeaders().get('SAP_ApplicationID')} " +
                  "reason=${error?.message}"
    message.setProperty('errorText', text)
    def log = messageLogFactory?.getMessageLog(message)
    log?.addCustomHeaderProperty('errorCategory', category)
    return message
}

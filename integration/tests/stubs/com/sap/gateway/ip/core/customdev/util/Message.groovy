package com.sap.gateway.ip.core.customdev.util

/**
 * Test double for the Cloud Integration Message class (only what our scripts use).
 * getProperty(String) shadows Groovy's property access, so tests must call getters.
 */
class Message {
    Object body
    Map headers = [:]
    Map props = [:]
    Object getBody(Class type) { body }
    void setBody(Object value) { body = value }
    Map getHeaders() { headers }
    Object getProperty(String name) { props[name] }
    void setProperty(String name, Object value) { props[name] = value }
    void setHeader(String name, Object value) { headers[name] = value }
}

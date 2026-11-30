package nimbus;

import groovy.lang.Binding;
import groovy.lang.GroovyClassLoader;
import groovy.lang.GroovyObject;
import groovy.lang.Script;
import java.io.File;
import java.nio.charset.StandardCharsets;
import org.apache.camel.Exchange;
import org.apache.camel.Processor;
import org.codehaus.groovy.runtime.InvokerHelper;

/**
 * Runs an unchanged Cloud Integration Groovy script inside Camel, using small stand-ins for the
 * SAP classes the script imports. This lets the same code be exercised without a tenant.
 */
final class CpiScript implements Processor {
    private static final GroovyClassLoader LOADER = new GroovyClassLoader(CpiScript.class.getClassLoader());

    static {
        LOADER.addClasspath(env("STUBS_DIR", "/app/stubs"));
        // The secure store stand-in reads the one secret this demo needs from the environment.
        new groovy.lang.GroovyShell(LOADER).evaluate(
            "com.sap.it.api.ITApiFactory.service = "
            + "[getUserCredential: { alias -> [password: System.getenv('ARIBA_SHARED_SECRET').toCharArray()] }]"
            + " as com.sap.it.api.securestore.SecureStoreService");
    }

    private final Class<?> script;

    CpiScript(String name) throws Exception {
        script = LOADER.parseClass(new File(env("SCRIPTS_DIR", "/app/scripts"), name + ".groovy"));
    }

    static String env(String name, String fallback) {
        String value = System.getenv(name);
        return value == null || value.isEmpty() ? fallback : value;
    }

    @Override
    public void process(Exchange exchange) throws Exception {
        GroovyObject message = (GroovyObject) LOADER
            .loadClass("com.sap.gateway.ip.core.customdev.util.Message").getDeclaredConstructor().newInstance();
        message.invokeMethod("setBody", new Object[] {exchange.getMessage().getBody(byte[].class)});
        exchange.getProperties().forEach((k, v) -> message.invokeMethod("setProperty", new Object[] {k, v}));

        // Camel keeps the caught exception outside getProperties(), and scripts also read headers.
        Throwable caught = exchange.getProperty(Exchange.EXCEPTION_CAUGHT, Throwable.class);
        if (caught != null) {
            message.invokeMethod("setProperty", new Object[] {"CamelExceptionCaught", caught});
        }
        exchange.getMessage().getHeaders().forEach((k, v) -> message.invokeMethod("setHeader", new Object[] {k, v}));

        Binding binding = new Binding();
        binding.setVariable("messageLogFactory", null);
        Script instance = InvokerHelper.createScript(script, binding);
        instance.invokeMethod("processData", message);

        // Copy back only what these scripts produce.
        for (String key : new String[] {"idempotencyKey", "errorCategory", "errorStatus", "errorText"}) {
            Object value = message.invokeMethod("getProperty", new Object[] {key});
            if (value != null) {
                exchange.setProperty(key, value);
            }
        }
        java.util.Map<?, ?> headers = (java.util.Map<?, ?>) message.invokeMethod("getHeaders", null);
        headers.forEach((k, v) -> exchange.getMessage().setHeader(k.toString(), v.toString()));
        Object body = message.invokeMethod("getBody", new Object[] {byte[].class});
        if (body instanceof String text) {
            body = text.getBytes(StandardCharsets.UTF_8);
        }
        exchange.getMessage().setBody(body);
    }
}

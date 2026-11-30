package nimbus;

import static nimbus.CpiScript.env;

import java.io.IOException;
import org.apache.camel.Exchange;
import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.component.file.GenericFile;
import org.apache.camel.component.http.HttpComponent;
import org.apache.camel.http.base.HttpOperationFailedException;
import org.apache.camel.support.processor.idempotent.FileIdempotentRepository;

/** Local equivalent of the nimbus_upload_hardened iFlow (see integration/build-sheets). */
public class UploadRoute extends RouteBuilder {

    @Override
    public void configure() throws Exception {
        var repository = FileIdempotentRepository.fileIdempotentRepository(
            new java.io.File(env("STATE_DIR", "/app/state"), "processed-keys.txt"), 10_000);
        getContext().getRegistry().bind("processedKeys", repository);

        // The HTTP library retries 429/503 on its own, even for POST. Turn that off: one retry policy, below.
        getContext().getComponent("http", HttpComponent.class)
            .setHttpClientConfigurer(builder -> builder.disableAutomaticRetries());

        String sftp = "sftp://itk@" + env("SFTP_HOST", "sftp") + ":22/%s?password=RAW({{env:SFTP_PASSWORD}})"
            + "&knownHostsFile=" + env("KNOWN_HOSTS", "/app/known_hosts") + "&strictHostKeyChecking=yes";
        String aribaUrl = env("ARIBA_URL", "http://ariba-stub:8080") + "/Buyer/fileupload?realm=" + env("REALM", "nimbus-T");

        // PERMANENT: bad content, or a 4xx. Move the file to logdir and do not retry.
        onException(IllegalArgumentException.class).handled(true).to("direct:permanent");
        onException(HttpOperationFailedException.class)
            .onWhen(e -> e.getProperty(Exchange.EXCEPTION_CAUGHT, HttpOperationFailedException.class).getStatusCode() < 500)
            .handled(true).to("direct:permanent");
        // TRANSIENT: 5xx or network. Retry, then leave the file for the next poll.
        onException(HttpOperationFailedException.class, IOException.class)
            .maximumRedeliveries(2).redeliveryDelay(2000)
            .process(new CpiScript("ClassifyError"))
            .log("TRANSIENT, file stays in indir: ${exchangeProperty.errorText}");

        from(String.format(sftp, "indir")
                + "&antInclude=*.zip&delete=true&readLock=changed&delay={{env:POLL_MS:5000}}")
            .routeId("nimbus-upload-hardened")
            // Keep the original ZIP: later steps replace the body with a request containing the secret.
            .process(e -> {
                byte[] zip = e.getMessage().getBody(byte[].class);
                e.setProperty("originalZip", zip);
                e.setProperty("originalName", e.getMessage().getBody() instanceof GenericFile<?> f
                    ? f.getFileName() : e.getMessage().getHeader(Exchange.FILE_NAME, String.class));
                e.getMessage().setBody(zip);
            })
            .process(new CpiScript("ValidateBatch"))
            // completionEager: a key is kept only if the upload inside this block succeeded.
            .idempotentConsumer(exchangeProperty("idempotencyKey"))
                .idempotentRepository("processedKeys").completionEager(true).skipDuplicate(false)
                .choice()
                    .when(exchangeProperty(Exchange.DUPLICATE_MESSAGE).isEqualTo(true))
                        .log("DUPLICATE skipped: ${exchangeProperty.originalName}")
                    .otherwise()
                        .setProperty("sharedSecretAlias", constant("NIMBUS_ARIBA_SECRET"))
                        .setProperty("aribaEvent", constant(env("ARIBA_EVENT", "Import Batch Data")))
                        .setProperty("fullLoad", constant(env("FULL_LOAD", "false")))
                        .setProperty("clientType", constant("CamelLocal"))
                        .process(new CpiScript("BuildMultipart"))
                        .removeHeaders("CamelFile*")
                        .setHeader(Exchange.HTTP_METHOD, constant("POST"))
                        .to(aribaUrl + "&bridgeEndpoint=true")
                        .log("UPLOADED ${exchangeProperty.originalName}")
                .end()
            .end();

        from("direct:permanent").routeId("nimbus-permanent-error")
            .process(new CpiScript("ClassifyError"))
            .log("PERMANENT, moved to logdir: ${exchangeProperty.errorText}")
            .removeHeaders("*")
            .setBody(exchangeProperty("originalZip"))
            .setHeader(Exchange.FILE_NAME, exchangeProperty("originalName"))
            .to(String.format(sftp, "logdir") + "&disconnect=true")
            .setBody(exchangeProperty("errorText"))
            .setHeader(Exchange.FILE_NAME, simple("${exchangeProperty.originalName}.error.txt"))
            .to(String.format(sftp, "logdir") + "&disconnect=true");
    }
}

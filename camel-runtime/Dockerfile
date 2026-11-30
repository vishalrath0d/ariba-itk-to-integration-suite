# Build context is the repository root, so the Cloud Integration scripts are shared, not copied.
FROM maven:3.9-eclipse-temurin-17 AS build
WORKDIR /build
COPY camel-runtime/pom.xml .
RUN mvn -q -B dependency:go-offline
COPY camel-runtime/src src
RUN mvn -q -B package

FROM eclipse-temurin:17-jre
WORKDIR /app
COPY --from=build /build/target/camel-upload.jar app.jar
COPY --from=build /build/target/lib lib
COPY integration/groovy scripts
COPY integration/tests/stubs stubs
RUN mkdir state && chown 1000 state
USER 1000
CMD ["java", "-cp", "app.jar:lib/*", "nimbus.Application"]

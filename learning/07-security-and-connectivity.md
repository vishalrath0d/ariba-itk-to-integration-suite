# Security and connectivity

- **In:** callers use a service key (OAuth client credentials) or client certificate, with the `ESBMessaging.send` role.
- **Out:** User Credentials, OAuth2 credentials, Secure Parameter, Keystore, Known Hosts, PGP keys.
- **Certificates:** know the chain; track expiry; rotate before it, with overlap.
- **Cloud Connector:** installed in the company network, opens an **outbound** tunnel; exposes only listed virtual hosts and paths; the virtual name hides the real host. Run it highly available in production.
- **Principals:** least privilege role collections; separate dev and prod credentials.
- **Data:** supplier and user files hold personal data; do not trace or log payloads.

Our legacy script passes the secret through a file descriptor so it is not visible in `ps`.
Ask yourself: why does Cloud Connector need no inbound firewall rule? Where would a leaked shared secret show up?

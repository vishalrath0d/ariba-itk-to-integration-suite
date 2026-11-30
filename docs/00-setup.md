# Setup: prerequisites, accounts, commands

## 1. Local stack (works today, no SAP account)

Needs Docker Desktop, Python 3.12+, `make`, `zip`, `curl`.

```bash
make env          # .env with random local passwords
make venv         # Python test tools
make up           # stand-in, SFTP, Prometheus, Grafana
make test         # Python and Groovy tests
make legacy-run   # one legacy ITK job, end to end
make assess       # interface inventory
make camel-e2e    # new side on Apache Camel, six behaviour checks
make reconcile    # old vs new; NEW=BTP once the real flow runs
make down
```

| Service | Address | Login |
|---|---|---|
| Ariba stand-in | http://localhost:8085/health | shared secret in `.env` |
| SFTP | localhost:2222 | `itk` / `SFTP_PASSWORD` |
| Prometheus | http://localhost:9095 | none |
| Grafana | http://localhost:3300 | `admin` / `GRAFANA_PASSWORD` |

## 1b. What we need from SAP, and why

| Need | What it is | Without it | Free today? |
|---|---|---|---|
| BTP account | Global account and subaccount | nothing below can be created | Trial offline |
| Integration Suite | A service **inside** BTP (not a separate product): Cloud Integration, API Management | iFlows cannot be built or run; Camel stands in | No |
| Ariba **test realm** + shared secret | Belongs to an Ariba customer | the upload target is our stand-in | No free realm found. The one Ariba trial checked ([Procurement Planning](https://www.sap.com/products/spend-management/direct-procurement-software/trial.html), 14 days) states that integration administration rights are not offered; not signed up for |
| S/4HANA data | Public sandbox API | | Yes, api.sap.com |
| ECC / IDoc | An ERP system | sample IDoc XML only | No |

## 2. SAP tenant (blocked on 2026-11-28)

SAP shows: "Our trial environment is temporarily offline", with no restore date
([notice](https://community.sap.com/t5/technology-blog-posts-by-sap/sap-trial-environments-current-availability/ba-p/14530369),
[trial page](https://www.sap.com/products/technology-platform/trial.html)).

| Route | Cost and catch |
|---|---|
| **A. Wait for the trial** | Free. Date unknown. Check the notice daily |
| **B. Pay-As-You-Go account with the Integration Suite `free` plan** | Needs billing details; check price and terms before signing. Free tenant is reported to be removed after 90 days unless upgraded ([SAP blog](https://community.sap.com/t5/technology-blog-posts-by-sap/integration-suite-provisioning-and-upgrading-a-free-tier-tenant/ba-p/13501860), not re-verified) |

For B: choose **only free plans**, set a budget alert, and delete the subaccount when done.
Start at [Discovery Center: Integration Suite](https://discovery-center.cloud.sap/serviceCatalog/integration-suite?region=all&tab=service_plan)
and [Using free service plans](https://help.sap.com/docs/btp/sap-business-technology-platform/using-free-service-plans).

### Once you have a global account
Cockpit: https://cockpit.btp.cloud.sap. Names can differ slightly between trial and paid accounts.

1. Create a subaccount `nimbus-dev`; enable Cloud Foundry and create a space `dev`.
2. **Entitlements > Edit > Add Service Plans**: Integration Suite (`free` or `trial`), Process Integration Runtime (`api`, `integration-flow`).
3. **Services > Service Marketplace > Integration Suite > Create** the subscription.
4. **Security > Users**: assign yourself `Integration_Provisioner`. Sign out and in.
5. Open Integration Suite > **Add Capabilities**: *Build Integration Scenarios* and *Manage APIs* (with Developer Hub).
6. Assign the new role collections (names start with `PI_` and `APIPortal.` / `AuthGroup.`).
7. Create a Process Integration Runtime instance (plan `api`) and a **service key** for FlashPipe and monitoring. Roles needed: [FlashPipe OAuth client](https://github.com/engswee/flashpipe/blob/main/docs/oauth_client.md).

Guide: [Set up Integration Suite trial](https://developers.sap.com/tutorials/cp-starter-isuite-onboard-subscribe/).

## 3. Cloud Connector (lets the tenant reach your Mac; nothing is exposed publicly)

1. Install a JDK from https://sapmachine.io (arm64). Check supported versions on the download page.
2. Download `sapcc-<version>-macosx-aarch64.tar.gz` from https://tools.hana.ondemand.com/#cloud (accept the licence yourself).
3. ```bash
   mkdir -p ~/sapcc && tar -xzf ~/Downloads/sapcc-*-macosx-aarch64.tar.gz -C ~/sapcc
   xattr -dr com.apple.quarantine ~/sapcc   # only after you have checked it came from SAP
   cd ~/sapcc && ./go.sh
   ```
4. Open https://localhost:8443, set your admin password, add the subaccount with Location ID `mac`.
5. **Cloud To On-Premise**, add two mappings:

| Type | Internal | Virtual | Extra |
|---|---|---|---|
| TCP | localhost:2222 | sftp.nimbus:22 | |
| HTTP | localhost:8085 | ariba.nimbus:80 | expose only `/Buyer` and `/Sourcing` (never `/_admin`) |

6. In the tenant: **Monitor > Manage Security > Connectivity Tests > SSH**, host `sftp.nimbus`, proxy On-Premise, Location ID `mac`. Copy the host key into the **Known Hosts** file and deploy it.

## 4. Tenant security material (Monitor > Manage Security)

| Name | Type | Value |
|---|---|---|
| `NIMBUS_SFTP` | User Credentials | `itk` + `SFTP_PASSWORD` |
| `NIMBUS_ARIBA_SECRET` | Secure Parameter / User Credentials | `ARIBA_SHARED_SECRET` |

Type the values into the tenant yourself. Never commit them or paste them into chat.
SAP's standard flows read a **Secure Parameter**; our script reads it through the same secure store call.

## 5. SAP Business Accelerator Hub (real S/4HANA sandbox API, free)

1. https://api.sap.com, sign in, open **Settings / Show API Key**.
2. Put it in `.env` as `SAP_API_HUB_KEY`.
3. Business Partner API: https://api.sap.com/api/API_BUSINESS_PARTNER/overview
   ```bash
   source .env && curl -s -H "APIKey: $SAP_API_HUB_KEY" \
     'https://sandbox.api.sap.com/s4hanacloud/sap/opu/odata/sap/API_BUSINESS_PARTNER/A_Supplier?$top=5&$format=json'
   ```

## 6. CI/CD secrets (GitHub > Settings > Secrets > Actions)
`FLASHPIPE_TMN_HOST`, `FLASHPIPE_OAUTH_HOST`, `FLASHPIPE_OAUTH_CLIENTID`, `FLASHPIPE_OAUTH_CLIENTSECRET`
(hosts without `https://`, all from the service key). Then run the **deploy** workflow.
After filling the `CPI_*` values in `.env`: `make tenant-monitoring`.

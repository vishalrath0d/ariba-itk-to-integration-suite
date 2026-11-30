# Transport and CI/CD

Ways to move content between tenants: manual export and import; **Content Transport** with Cloud Transport Management or CTS+; **APIs** from a pipeline.

| Tool | Note |
|---|---|
| [FlashPipe](https://github.com/engswee/flashpipe) | Community CLI: update, deploy, sync. Used here |
| [SAP CI/CD actions](https://github.com/SAP/cicd-actions-for-sap-integration-suite) | SAP's GitHub actions; more setup |
| Cloud Transport Management | Enterprise approval and transport |

Practice: configuration per environment through externalized parameters; secrets stay in the tenant; Git holds the exported artifact; review before deploy.
Read `.github/workflows/`. Ask yourself: how do you roll back a flow?

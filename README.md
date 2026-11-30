# Ariba ITK to SAP Integration Suite

Migrating a fictional manufacturer's legacy Ariba Integration Toolkit batch jobs to SAP Integration Suite: assessment, redesign, parallel run, reconciliation and cutover.

> Personal learning project. No client data, no real Ariba realm, no real ERP.

## Architecture

```mermaid
flowchart LR
  subgraph old[Legacy]
    CRON[cron] --> ITK[toolkit client]
  end
  subgraph new[Redesigned upload]
    SFTP[(SFTP indir)] --> V[validate] --> I[duplicate guard] --> P[upload with retry]
    P -- permanent error --> LOG[(SFTP logdir)]
  end
  ITK -- form post --> ARIBA[Ariba stand-in]
  P -- form post --> ARIBA
  ARIBA --> R[reconcile old vs new]
  new -. metrics .-> G[Prometheus and Grafana]
```

The redesigned upload runs on Apache Camel today; the target is SAP Cloud Integration.

## Status

| Part | State |
|---|---|
| Legacy client, Ariba stand-in, SFTP, assessment, reconciliation | **Runs locally, tested** |
| Prometheus and Grafana | **Runs locally** |
| Hardened upload on [Apache Camel](camel-runtime/README.md) (not SAP Cloud Integration) | **Runs locally, tested end to end** |
| Groovy scripts | **Unit tested and run inside Camel** with stand-ins for SAP classes, not yet run in a tenant |
| iFlows, API Management, Cloud Connector, deploy pipeline, tenant monitoring | **Written, not yet run**: SAP trials are offline |

## Quick start
Needs Docker running, Python 3.12+, `make`.
```bash
make demo     # build, start, test, parallel run, then print where to verify
make down
```
Step by step with expected results: [walkthrough](docs/walkthrough.md). Accounts and tenant setup: [setup](docs/00-setup.md).

## What is real and what is not
| Item | |
|---|---|
| Legacy client | Our script following SAP's documented form-post protocol and option names. The real toolkit is licensed software |
| Ariba | Local stand-in; response bodies are our assumption |
| CSV columns | Illustrative, not Ariba's templates |
| SAP standard flows | SAP's published package, downloaded on demand |
| S/4HANA | SAP's public sandbox API (flow not built yet) |

## Layout
`legacy-itk/` old estate · `camel-runtime/` local new side · `ariba-stub/` stand-in · `connectivity/` SFTP · `integration/` build sheets, scripts, tests ·
`api-management/` · `observability/` · `tools/` · `docs/` · `learning/` start at [00](learning/00-start-here.md)

Docs: [walkthrough](docs/walkthrough.md) · [setup](docs/00-setup.md) · [decisions](docs/architecture/decisions.md) · [cutover](docs/migration/cutover-runbook.md) · [inventory](docs/migration/interface-inventory.md)

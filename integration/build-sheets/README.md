# Flows

"F1, F2..." in the plan means "flow 1, flow 2". Real names:

| Plan | Artifact ID | How you get it |
|---|---|---|
| F1 | SAP "Integration Toolkit" upload (Buying) | Import (`scripts/fetch-sap-package.sh`), configure |
| F2 | `nimbus_upload_hardened` | Build from [upload-hardened.md](upload-hardened.md) |
| F3 | SAP toolkit download | Import, configure |
| F4 | `nimbus_s4_supplier_sync` | [s4-supplier-sync.md](s4-supplier-sync.md) |
| F5 | `nimbus_idoc_orders_inbound` | [idoc-inbound.md](idoc-inbound.md) |

## Configure the SAP standard upload (F1)
| Parameter | Value |
|---|---|
| sftp_address | `sftp.nimbus:22` |
| sftp_proxy_type / location id | On-Premise / `mac` |
| upload_directory | `indir` |
| upload_file_type | `zip` |
| download_credential / upload credential | `NIMBUS_SFTP` |
| datacenter | `other` (set the value mapping for `other` to `http://ariba.nimbus/`, trailing slash needed) |
| realm | `nimbus-T` |
| event / operation | `Import Batch Data` / `Load` |
| sharedsecretpath | `NIMBUS_ARIBA_SECRET` |

The Ariba HTTP receiver must use proxy type **On-Premise** with Location ID `mac`; if the imported flow
does not expose that setting, change it in the editor. Email steps need an SMTP server: remove them or
point them at a test mailbox. The package dates from 2022, so expect small fixes.

Test file: `python3 tools/generate_data.py --out /tmp/batch --zip`, then upload `BTP.zip` to `indir`.

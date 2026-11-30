# Build sheet: nimbus_upload_hardened

Package `Nimbus Procurement`. Not yet verified in a tenant: note every change you have to make.

```mermaid
flowchart LR
  S[SFTP sender<br/>indir/*.zip] --> V[Script: ValidateBatch] --> I[Idempotent Process Call] --> P[Content Modifier] --> M[Script: BuildMultipart] --> H[Request Reply<br/>HTTP to Ariba] --> E((End))
  X[Exception subprocess] --> C[Script: ClassifyError] --> R{category}
  R -- PERMANENT --> L[SFTP to logdir] --> EE((End))
  R -- TRANSIENT --> F((Error end: file stays, next poll retries))
```

1. **Sender, SFTP:** directory `{{indir}}`, file `*.zip`, address `{{sftpAddress}}`, On-Premise, Location `{{locationId}}`, credential `{{sftpCredential}}`, post-processing *Delete File* (runs only on success), schedule every `{{pollMinutes}}` minutes.
2. **Script** `ValidateBatch.groovy` (upload from `integration/groovy`).
3. **Idempotent Process Call:** message ID `${property.idempotencyKey}`, skip duplicates. Local process contains steps 4-6.
4. **Content Modifier**, exchange properties: `sharedSecretAlias`=`{{secretAlias}}`, `aribaEvent`=`{{event}}`, `fullLoad`=`{{fullLoad}}`.
5. **Script** `BuildMultipart.groovy`.
6. **Request Reply**, HTTP: `{{aribaBaseUrl}}/Buyer/fileupload?realm={{realm}}`, POST, On-Premise, request header `Content-Type`, throw exception on failure, timeout 120000.
7. **Exception subprocess:** `ClassifyError.groovy`, router on `${property.errorCategory} = 'PERMANENT'`; permanent: send `${property.errorText}` to `logdir` and copy the original file there (save the body to a property before step 5); transient: Error End.

Defaults: `aribaBaseUrl=http://ariba.nimbus`, `realm=nimbus-T`, `fullLoad=false`.

**Verify in the tenant:** after a failed upload, dropping the same data again must be processed, not skipped.

**Never enable trace in production:** after step 5 the body contains the shared secret.

## Test cases (all five must pass)
| Case | How | Expected |
|---|---|---|
| Success | good ZIP | 200, file deleted, journal shows client `BTP` |
| Bad file | CSV named `Evil.csv` | no call to Ariba, file in `logdir` |
| Wrong secret | change the security material | 401, PERMANENT, file in `logdir` |
| Outage | `curl -X POST 'localhost:8085/_admin/faults?count=1'` | first poll fails, next succeeds |
| Duplicate | upload the same data twice | second is skipped |

Then run `make legacy-run` with the same data and `make reconcile`.

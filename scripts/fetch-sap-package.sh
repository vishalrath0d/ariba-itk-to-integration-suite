#!/usr/bin/env bash
# Downloads SAP's published "Integration Toolkit" package (Apache-2.0) for import into the tenant.
set -euo pipefail
cd "$(dirname "$0")/../integration/standard-package"
curl -fsSL -o SAPAribaIntegrationToolkit.zip \
  https://raw.githubusercontent.com/SAP/apibusinesshub-integration-recipes/master/Recipes/for/saparibaintegrationtoolkit/SAPAribaIntegrationToolkit.zip
echo "Saved $(pwd)/SAPAribaIntegrationToolkit.zip"
echo "Import: Integration Suite > Design > Integrations and APIs > Import"

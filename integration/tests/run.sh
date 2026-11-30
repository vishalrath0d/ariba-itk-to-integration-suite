#!/usr/bin/env bash
# Runs the Groovy tests in a container, so no local Groovy or Java is needed.
set -euo pipefail
cd "$(dirname "$0")/../.."
docker run --rm -v "$PWD":/work -w /work groovy:4.0-jdk17 groovy -cp integration/tests/stubs integration/tests/RunTests.groovy

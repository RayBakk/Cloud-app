#!/usr/bin/env bash
set -euo pipefail
VERSION="${1:?usage: release.sh <version>}"
BUCKET="${ARTIFACT_BUCKET:?set ARTIFACT_BUCKET first}"
mkdir -p dist
(cd api && zip -q "../dist/api-${VERSION}.zip" lambda_function.py validation.py)
aws s3 cp "dist/api-${VERSION}.zip" "s3://${BUCKET}/api/api-${VERSION}.zip"

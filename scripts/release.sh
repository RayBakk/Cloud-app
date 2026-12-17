#!/usr/bin/env bash
set -euo pipefail
VERSION="${1:?usage: release.sh <version>}"
BUCKET="${ARTIFACT_BUCKET:?set ARTIFACT_BUCKET first}"
rm -rf dist && mkdir -p dist
(cd api && zip -q "../dist/api-${VERSION}.zip" lambda_function.py validation.py)
(cd web && zip -q -r "../dist/web-${VERSION}.zip" . -x "__pycache__/*" "*.pyc")
aws s3 cp "dist/api-${VERSION}.zip" "s3://${BUCKET}/api/api-${VERSION}.zip"
aws s3 cp "dist/web-${VERSION}.zip" "s3://${BUCKET}/web/web-${VERSION}.zip"

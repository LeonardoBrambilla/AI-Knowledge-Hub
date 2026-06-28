#!/bin/bash

ACR_LOGIN_SERVER="${1:-aiknowledgeacr.azurecr.io}"
IMAGE_TAG="${2:-latest}"

# Build
bash scripts/build.sh $ACR_LOGIN_SERVER $IMAGE_TAG

# Push
bash scripts/push.sh $ACR_LOGIN_SERVER $IMAGE_TAG

echo "✨ Build and push completed!"

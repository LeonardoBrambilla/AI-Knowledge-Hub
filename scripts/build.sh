#!/bin/bash

# Variáveis
ACR_LOGIN_SERVER="${1:-aiknowledgeacr.azurecr.io}"
IMAGE_NAME="ai-knowledge-hub"
IMAGE_TAG="${2:-latest}"
DOCKER_FILE="${3:-Dockerfile}"

echo "🔨 Building Docker image..."
echo "Registry: $ACR_LOGIN_SERVER"
echo "Image: $IMAGE_NAME:$IMAGE_TAG"

# Build
docker build \
  -f $DOCKER_FILE \
  -t $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG \
  -t $ACR_LOGIN_SERVER/$IMAGE_NAME:latest \
  .

if [ $? -eq 0 ]; then
  echo "✅ Build completed successfully"
else
  echo "❌ Build failed"
  exit 1
fi
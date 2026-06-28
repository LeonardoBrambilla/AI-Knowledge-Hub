#!/bin/bash

ACR_LOGIN_SERVER="${1:-aiknowledgeacr.azurecr.io}"
IMAGE_NAME="ai-knowledge-hub"
IMAGE_TAG="${2:-latest}"

echo "🔐 Logging in to Azure Container Registry..."
az acr login --name $(echo $ACR_LOGIN_SERVER | cut -d'.' -f1)

echo "📤 Pushing image to ACR..."
docker push $ACR_LOGIN_SERVER/$IMAGE_NAME:$IMAGE_TAG
docker push $ACR_LOGIN_SERVER/$IMAGE_NAME:latest

if [ $? -eq 0 ]; then
  echo "✅ Push completed successfully"
else
  echo "❌ Push failed"
  exit 1
fi
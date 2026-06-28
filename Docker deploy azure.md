# 🐳 Docker & Deployment - AI Knowledge Hub Azure

## 1️⃣ Dockerfile

### `Dockerfile`

```dockerfile
# Build stage
FROM python:3.12-slim as builder

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    postgresql-client \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar Python dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Final stage
FROM python:3.12-slim

WORKDIR /app

# Instalar apenas dependências de runtime
RUN apt-get update && apt-get install -y \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copiar Python packages do builder
COPY --from=builder /root/.local /root/.local

# Adicionar user local ao PATH
ENV PATH=/root/.local/bin:$PATH

# Copiar aplicação
COPY app ./app
COPY .env .env
COPY main.py .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expor porta
EXPOSE 8000

# Comando de inicialização
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### `Dockerfile.prod`

```dockerfile
# Build stage para produção
FROM python:3.12-slim as builder

WORKDIR /build

# Instalar ferramentas de build
RUN apt-get update && apt-get install -y \
    build-essential \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .

# Criar wheelhouse
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /build/wheels -r requirements.txt

# Final stage
FROM python:3.12-slim

WORKDIR /app

# Instalar dependências de runtime
RUN apt-get update && apt-get install -y \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Criar user não-root
RUN useradd -m -u 1000 appuser

# Copiar wheels
COPY --from=builder /build/wheels /wheels
COPY --from=builder /build/requirements.txt .

# Instalar dependências
RUN pip install --no-cache /wheels/*

# Copiar aplicação
COPY app ./app
COPY main.py .
COPY .env .

# Dar permissão
RUN chown -R appuser:appuser /app

# Trocar para user não-root
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expor porta
EXPOSE 8000

# Comando otimizado para produção
CMD ["gunicorn", "main:app", "--workers", "4", "--worker-class", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "--error-logfile", "-"]
```

---

## 2️⃣ Docker Compose

### `docker-compose.yml` (Desenvolvimento)

```yaml
version: '3.9'

services:
  # FastAPI Backend
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: ai-knowledge-api
    ports:
      - "8000:8000"
    environment:
      - AZURE_OPENAI_ENDPOINT=${AZURE_OPENAI_ENDPOINT}
      - AZURE_OPENAI_API_KEY=${AZURE_OPENAI_API_KEY}
      - AZURE_OPENAI_API_VERSION=${AZURE_OPENAI_API_VERSION}
      - AZURE_SEARCH_ENDPOINT=${AZURE_SEARCH_ENDPOINT}
      - AZURE_SEARCH_ADMIN_KEY=${AZURE_SEARCH_ADMIN_KEY}
      - AZURE_SEARCH_INDEX_NAME=${AZURE_SEARCH_INDEX_NAME}
      - AZURE_STORAGE_ACCOUNT_NAME=${AZURE_STORAGE_ACCOUNT_NAME}
      - AZURE_STORAGE_ACCOUNT_KEY=${AZURE_STORAGE_ACCOUNT_KEY}
      - AZURE_STORAGE_CONTAINER=${AZURE_STORAGE_CONTAINER}
      - DATABASE_URL=postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/knowledge_hub
      - LOG_LEVEL=INFO
    depends_on:
      postgres:
        condition: service_healthy
    volumes:
      - ./app:/app/app
    networks:
      - app-network
    restart: unless-stopped

  # PostgreSQL Database
  postgres:
    image: postgres:16-alpine
    container_name: ai-knowledge-db
    environment:
      - POSTGRES_USER=${POSTGRES_USER:-azureuser}
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD:-senhaSegura123!}
      - POSTGRES_DB=knowledge_hub
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./migrations:/docker-entrypoint-initdb.d
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-azureuser}"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - app-network
    restart: unless-stopped

  # pgAdmin (Desenvolvimento)
  pgadmin:
    image: dpage/pgadmin4:latest
    container_name: ai-knowledge-pgadmin
    environment:
      - PGADMIN_DEFAULT_EMAIL=admin@example.com
      - PGADMIN_DEFAULT_PASSWORD=admin
    ports:
      - "5050:80"
    depends_on:
      - postgres
    networks:
      - app-network
    restart: unless-stopped

volumes:
  postgres_data:
    driver: local

networks:
  app-network:
    driver: bridge
```

### `docker-compose.prod.yml` (Produção)

```yaml
version: '3.9'

services:
  # FastAPI Backend (Produção)
  api:
    image: ${ACR_LOGIN_SERVER}/ai-knowledge-hub:${IMAGE_TAG:-latest}
    container_name: ai-knowledge-api-prod
    ports:
      - "8000:8000"
    environment:
      - AZURE_OPENAI_ENDPOINT=${AZURE_OPENAI_ENDPOINT}
      - AZURE_OPENAI_API_KEY=${AZURE_OPENAI_API_KEY}
      - AZURE_OPENAI_API_VERSION=${AZURE_OPENAI_API_VERSION}
      - AZURE_SEARCH_ENDPOINT=${AZURE_SEARCH_ENDPOINT}
      - AZURE_SEARCH_ADMIN_KEY=${AZURE_SEARCH_ADMIN_KEY}
      - AZURE_SEARCH_INDEX_NAME=${AZURE_SEARCH_INDEX_NAME}
      - AZURE_STORAGE_ACCOUNT_NAME=${AZURE_STORAGE_ACCOUNT_NAME}
      - AZURE_STORAGE_ACCOUNT_KEY=${AZURE_STORAGE_ACCOUNT_KEY}
      - AZURE_STORAGE_CONTAINER=${AZURE_STORAGE_CONTAINER}
      - DATABASE_URL=postgresql://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/knowledge_hub
      - LOG_LEVEL=INFO
      - APPINSIGHTS_INSTRUMENTATION_KEY=${APPINSIGHTS_INSTRUMENTATION_KEY}
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - app-network
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 30s

  # PostgreSQL (Produção)
  postgres:
    image: postgres:16-alpine
    container_name: ai-knowledge-db-prod
    environment:
      - POSTGRES_USER=${POSTGRES_USER}
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
      - POSTGRES_DB=knowledge_hub
    volumes:
      - postgres_data_prod:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - app-network
    restart: always

volumes:
  postgres_data_prod:
    driver: local

networks:
  app-network:
    driver: bridge
```

---

## 3️⃣ Build & Push para Azure Container Registry

### `scripts/build.sh`

```bash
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
```

### `scripts/push.sh`

```bash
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
```

### `scripts/build-and-push.sh`

```bash
#!/bin/bash

ACR_LOGIN_SERVER="${1:-aiknowledgeacr.azurecr.io}"
IMAGE_TAG="${2:-latest}"

# Build
bash scripts/build.sh $ACR_LOGIN_SERVER $IMAGE_TAG

# Push
bash scripts/push.sh $ACR_LOGIN_SERVER $IMAGE_TAG

echo "✨ Build and push completed!"
```

---

## 4️⃣ Terraform IaC para Azure

### `infrastructure/terraform/main.tf`

```hcl
terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }

  backend "azurerm" {
    resource_group_name  = "terraform-state"
    storage_account_name = "tfstate"
    container_name       = "tfstate"
    key                  = "ai-knowledge-hub.tfstate"
  }
}

provider "azurerm" {
  features {}
}

# Resource Group
resource "azurerm_resource_group" "main" {
  name     = var.resource_group_name
  location = var.location

  tags = {
    environment = var.environment
    project     = "ai-knowledge-hub"
  }
}

# Azure Container Registry
resource "azurerm_container_registry" "acr" {
  name                = var.acr_name
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  sku                 = "Standard"
  admin_enabled       = true

  tags = azurerm_resource_group.main.tags
}

# Storage Account
resource "azurerm_storage_account" "storage" {
  name                     = var.storage_account_name
  resource_group_name      = azurerm_resource_group.main.name
  location                 = azurerm_resource_group.main.location
  account_tier             = "Standard"
  account_replication_type = "LRS"

  tags = azurerm_resource_group.main.tags
}

resource "azurerm_storage_container" "documents" {
  name                  = "documents"
  storage_account_name  = azurerm_storage_account.storage.name
  container_access_type = "private"
}

# PostgreSQL Database
resource "azurerm_postgresql_flexible_server" "postgres" {
  name                          = var.postgres_server_name
  resource_group_name           = azurerm_resource_group.main.name
  location                      = azurerm_resource_group.main.location
  version                       = "16"
  administrator_login           = var.postgres_admin_username
  administrator_password        = var.postgres_admin_password
  backup_retention_days         = 7
  geo_redundant_backup_enabled  = false

  sku_name   = "B_Standard_B1ms"
  storage_mb = 32768

  tags = azurerm_resource_group.main.tags
}

# Database
resource "azurerm_postgresql_flexible_server_database" "knowledge_hub" {
  name       = "knowledge_hub"
  server_id  = azurerm_postgresql_flexible_server.postgres.id
  charset    = "UTF8"
  collation  = "en_US.utf8"
}

# App Service Plan
resource "azurerm_service_plan" "app" {
  name                = var.app_service_plan_name
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  os_type             = "Linux"
  sku_name            = "B1"

  tags = azurerm_resource_group.main.tags
}

# App Service
resource "azurerm_linux_web_app" "app" {
  name                = var.app_service_name
  resource_group_name = azurerm_resource_group.main.name
  location            = azurerm_resource_group.main.location
  service_plan_id     = azurerm_service_plan.app.id

  app_settings = {
    DOCKER_REGISTRY_SERVER_URL      = "https://${azurerm_container_registry.acr.login_server}"
    DOCKER_REGISTRY_SERVER_USERNAME = azurerm_container_registry.acr.admin_username
    DOCKER_REGISTRY_SERVER_PASSWORD = azurerm_container_registry.acr.admin_password
    WEBSITES_ENABLE_APP_SERVICE_STORAGE = false
  }

  site_config {
    application_stack {
      docker_image_name   = "${azurerm_container_registry.acr.login_server}/ai-knowledge-hub:latest"
      docker_registry_url = "https://${azurerm_container_registry.acr.login_server}"
    }
  }

  tags = azurerm_resource_group.main.tags
}

# Application Insights
resource "azurerm_application_insights" "appinsights" {
  name                = var.appinsights_name
  location            = azurerm_resource_group.main.location
  resource_group_name = azurerm_resource_group.main.name
  application_type    = "web"

  tags = azurerm_resource_group.main.tags
}
```

### `infrastructure/terraform/variables.tf`

```hcl
variable "resource_group_name" {
  default = "ai-knowledge-hub"
  type    = string
}

variable "location" {
  default = "eastus"
  type    = string
}

variable "environment" {
  default = "production"
  type    = string
}

variable "acr_name" {
  default = "aiknowledgeacr"
  type    = string
}

variable "storage_account_name" {
  default = "aiknowledgestorage"
  type    = string
}

variable "postgres_server_name" {
  default = "ai-knowledge-db"
  type    = string
}

variable "postgres_admin_username" {
  type      = string
  sensitive = true
}

variable "postgres_admin_password" {
  type      = string
  sensitive = true
}

variable "app_service_plan_name" {
  default = "ai-knowledge-plan"
  type    = string
}

variable "app_service_name" {
  default = "ai-knowledge-app"
  type    = string
}

variable "appinsights_name" {
  default = "ai-knowledge-insights"
  type    = string
}
```

### `infrastructure/terraform/outputs.tf`

```hcl
output "acr_login_server" {
  value = azurerm_container_registry.acr.login_server
}

output "app_service_url" {
  value = "https://${azurerm_linux_web_app.app.default_hostname}"
}

output "postgres_fqdn" {
  value = azurerm_postgresql_flexible_server.postgres.fqdn
}

output "storage_account_name" {
  value = azurerm_storage_account.storage.name
}

output "appinsights_instrumentation_key" {
  value     = azurerm_application_insights.appinsights.instrumentation_key
  sensitive = true
}
```

---

## 5️⃣ Deploy Guide

### Pré-requisitos

```bash
# Instalar Azure CLI
curl -sL https://aka.ms/InstallAzureCLIDeb | sudo bash

# Instalar Terraform
wget https://releases.hashicorp.com/terraform/1.6.0/terraform_1.6.0_linux_amd64.zip
unzip terraform_1.6.0_linux_amd64.zip
sudo mv terraform /usr/local/bin/

# Instalar Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Fazer login no Azure
az login
```

### Fase 1: Configuração Inicial

```bash
# 1. Criar resource group
az group create \
  --name ai-knowledge-hub \
  --location eastus

# 2. Criar storage para Terraform state
az storage account create \
  --name tfstate \
  --resource-group ai-knowledge-hub \
  --location eastus \
  --sku Standard_LRS

az storage container create \
  --name tfstate \
  --account-name tfstate

# 3. Criar Azure Container Registry
az acr create \
  --resource-group ai-knowledge-hub \
  --name aiknowledgeacr \
  --sku Basic

# 4. Fazer login no ACR
az acr login --name aiknowledgeacr
```

### Fase 2: Build & Push

```bash
# 1. Fazer build da imagem
docker build -t aiknowledgeacr.azurecr.io/ai-knowledge-hub:latest .

# 2. Push para ACR
docker push aiknowledgeacr.azurecr.io/ai-knowledge-hub:latest

# Ou usar script
bash scripts/build-and-push.sh aiknowledgeacr.azurecr.io latest
```

### Fase 3: Terraform Deploy

```bash
# 1. Navegar para terraform
cd infrastructure/terraform

# 2. Inicializar Terraform
terraform init

# 3. Planejar deployment
terraform plan -out=tfplan

# 4. Aplicar configuração
terraform apply tfplan

# 5. Obter outputs
terraform output
```

### Fase 4: Configurar App Service

```bash
# 1. Copiar saída do Terraform
ACR_LOGIN_SERVER=$(terraform output -raw acr_login_server)
APP_SERVICE_NAME="ai-knowledge-app"
RESOURCE_GROUP="ai-knowledge-hub"

# 2. Configurar variáveis de ambiente
az webapp config appsettings set \
  --resource-group $RESOURCE_GROUP \
  --name $APP_SERVICE_NAME \
  --settings \
    AZURE_OPENAI_ENDPOINT=$AZURE_OPENAI_ENDPOINT \
    AZURE_OPENAI_API_KEY=$AZURE_OPENAI_API_KEY \
    AZURE_OPENAI_API_VERSION=2024-02-15-preview \
    AZURE_SEARCH_ENDPOINT=$AZURE_SEARCH_ENDPOINT \
    AZURE_SEARCH_ADMIN_KEY=$AZURE_SEARCH_ADMIN_KEY \
    AZURE_SEARCH_INDEX_NAME=documents \
    AZURE_STORAGE_ACCOUNT_NAME=$AZURE_STORAGE_ACCOUNT_NAME \
    AZURE_STORAGE_ACCOUNT_KEY=$AZURE_STORAGE_ACCOUNT_KEY \
    DATABASE_URL=$DATABASE_URL \
    LOG_LEVEL=INFO

# 3. Configurar deployment a partir de ACR
az webapp deployment container config \
  --resource-group $RESOURCE_GROUP \
  --name $APP_SERVICE_NAME \
  --enable-cd true \
  --docker-registry-server-url https://$ACR_LOGIN_SERVER \
  --docker-registry-server-username $(az acr credential show --name aiknowledgeacr --query username -o tsv) \
  --docker-registry-server-password $(az acr credential show --name aiknowledgeacr --query passwords[0].value -o tsv)

# 4. Deploy
az webapp deployment container config \
  --resource-group $RESOURCE_GROUP \
  --name $APP_SERVICE_NAME \
  --docker-custom-image-name $ACR_LOGIN_SERVER/ai-knowledge-hub:latest \
  --docker-registry-server-url https://$ACR_LOGIN_SERVER
```

### Fase 5: Monitoramento

```bash
# 1. Ver logs da aplicação
az webapp log tail --resource-group ai-knowledge-hub --name ai-knowledge-app

# 2. Configurar Application Insights
az monitor app-insights component create \
  --app ai-knowledge-insights \
  --location eastus \
  --resource-group ai-knowledge-hub \
  --application-type web

# 3. Verificar health da API
curl https://ai-knowledge-app.azurewebsites.net/health
```

---

## 6️⃣ CI/CD com Azure DevOps

### `azure-pipelines.yml`

```yaml
trigger:
  - main

pool:
  vmImage: 'ubuntu-latest'

variables:
  dockerRegistryServiceConnection: 'aiknowledgeacr'
  imageRepository: 'ai-knowledge-hub'
  containerRegistry: 'aiknowledgeacr.azurecr.io'
  dockerfilePath: '$(Build.SourcesDirectory)/Dockerfile'
  tag: '$(Build.BuildId)'

stages:
  - stage: Build
    displayName: Build and Push
    jobs:
      - job: BuildImage
        displayName: Build Docker Image
        steps:
          - task: Docker@2
            displayName: Build and Push
            inputs:
              command: buildAndPush
              repository: $(imageRepository)
              dockerfile: $(dockerfilePath)
              containerRegistry: $(dockerRegistryServiceConnection)
              tags: |
                $(tag)
                latest

  - stage: Deploy
    displayName: Deploy to Azure
    dependsOn: Build
    condition: succeeded()
    jobs:
      - deployment: DeployToAppService
        displayName: Deploy to App Service
        environment:
          name: production
        strategy:
          runOnce:
            deploy:
              steps:
                - task: AzureWebApp@1
                  displayName: Deploy Azure Web App
                  inputs:
                    azureSubscription: 'Azure Connection'
                    appName: 'ai-knowledge-app'
                    package: $(Pipeline.Workspace)
                    containerImageName: '$(containerRegistry)/$(imageRepository):$(tag)'
                    webAppPackage: '$(Pipeline.Workspace)'

                - task: AzureAppServiceSettings@1
                  displayName: Update App Settings
                  inputs:
                    azureSubscription: 'Azure Connection'
                    appName: 'ai-knowledge-app'
                    resourceGroupName: 'ai-knowledge-hub'
                    appSettings: |
                      [
                        {
                          "name": "DOCKER_REGISTRY_SERVER_URL",
                          "value": "https://$(containerRegistry)",
                          "slotSetting": false
                        }
                      ]
```

---

## 7️⃣ Checklist de Deployment

- [ ] Criar Resource Group no Azure
- [ ] Provisionar Azure Container Registry
- [ ] Criar armazenamento para Terraform state
- [ ] Fazer build da imagem Docker
- [ ] Push para ACR
- [ ] Aplicar Terraform
- [ ] Configurar variáveis de ambiente
- [ ] Configurar App Service
- [ ] Fazer deploy da aplicação
- [ ] Testar health check
- [ ] Configurar Application Insights
- [ ] Setup CI/CD pipeline
- [ ] Testar em produção
- [ ] Configurar backups

---

## 8️⃣ Troubleshooting

### Erro: "Failed to pull image from registry"

```bash
# Verificar credentials
az acr credential show --name aiknowledgeacr

# Renovar credenciais no App Service
az webapp deployment container config \
  --resource-group ai-knowledge-hub \
  --name ai-knowledge-app \
  --docker-registry-server-username $(az acr credential show --name aiknowledgeacr --query username -o tsv) \
  --docker-registry-server-password $(az acr credential show --name aiknowledgeacr --query passwords[0].value -o tsv)
```

### Erro: "Database connection refused"

```bash
# Verificar firewall do PostgreSQL
az postgres flexible-server firewall-rule create \
  --resource-group ai-knowledge-hub \
  --name allow-app \
  --server-name ai-knowledge-db \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 255.255.255.255
```

### Verificar logs

```bash
# Logs em tempo real
az webapp log tail --resource-group ai-knowledge-hub --name ai-knowledge-app

# Acessar SSH
az webapp remote-connection create \
  --resource-group ai-knowledge-hub \
  --name ai-knowledge-app
```

---

## 9️⃣ Limpeza de Recursos

```bash
# Destruir com Terraform
cd infrastructure/terraform
terraform destroy

# Ou manualmente
az group delete \
  --name ai-knowledge-hub \
  --yes --no-wait

# Deletar storage do Terraform state
az storage account delete \
  --name tfstate \
  --resource-group terraform-state \
  --yes
```

---

## 🔟 Custos Estimados (Azure)

| Serviço | SKU | Custo/Mês |
|---------|-----|-----------|
| Azure App Service | B1 | ~$15 |
| PostgreSQL | Standard_B1ms | ~$35 |
| Storage Account | LRS | ~$5 |
| Application Insights | 1GB/dia | ~$15 |
| **Total** | | **~$70/mês** |

*Preços em USD, sujeitos a alterações*

---

## Próximas Etapas

1. ✅ Configurar recursos Azure
2. ✅ Build e push da imagem
3. ✅ Deploy com Terraform
4. ✅ Configurar CI/CD
5. ✅ Monitorar em produção
6. ✅ Escalar conforme necessário
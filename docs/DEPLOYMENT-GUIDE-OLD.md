# 🚀 Guía de Deployment en Azure

## Arquitectura de Deployment

```
Internet
    │
    ▼
[Azure Front Door / API Management]
    │
    ├─► [Azure Container Apps]
    │       └─► Agente LangGraph (FastAPI)
    │
    ├─► [Azure OpenAI Service]
    │       └─► GPT-4 Model
    │
    ├─► [Azure Cosmos DB]
    │       └─► Conversaciones y Estado
    │
    ├─► [Azure Storage]
    │       └─► Datos satelitales/radar en caché
    │
    └─► [Application Insights]
            └─► Logs y Telemetría
```

---

## Paso 1: Preparar Recursos Azure

### 1.1 Crear Resource Group

```bash
# Variables
RESOURCE_GROUP="rg-agente-conversacional"
LOCATION="eastus"  # o tu región preferida

# Crear grupo de recursos
az group create \
  --name $RESOURCE_GROUP \
  --location $LOCATION
```

### 1.2 Azure OpenAI Service

```bash
OPENAI_NAME="openai-agente-$(date +%s)"

# Crear recurso de OpenAI
az cognitiveservices account create \
  --name $OPENAI_NAME \
  --resource-group $RESOURCE_GROUP \
  --kind OpenAI \
  --sku S0 \
  --location eastus

# Obtener endpoint y key
OPENAI_ENDPOINT=$(az cognitiveservices account show \
  --name $OPENAI_NAME \
  --resource-group $RESOURCE_GROUP \
  --query properties.endpoint -o tsv)

OPENAI_KEY=$(az cognitiveservices account keys list \
  --name $OPENAI_NAME \
  --resource-group $RESOURCE_GROUP \
  --query key1 -o tsv)

# Desplegar modelo GPT-4
az cognitiveservices account deployment create \
  --name $OPENAI_NAME \
  --resource-group $RESOURCE_GROUP \
  --deployment-name gpt-4 \
  --model-name gpt-4 \
  --model-version "0613" \
  --model-format OpenAI \
  --sku-name "Standard" \
  --sku-capacity 10

echo "OpenAI Endpoint: $OPENAI_ENDPOINT"
echo "OpenAI Key: $OPENAI_KEY"
```

### 1.3 Azure Cosmos DB

```bash
COSMOS_NAME="cosmos-agente-$(date +%s)"

# Crear Cosmos DB con API NoSQL
az cosmosdb create \
  --name $COSMOS_NAME \
  --resource-group $RESOURCE_GROUP \
  --kind GlobalDocumentDB \
  --default-consistency-level Session \
  --locations regionName=$LOCATION failoverPriority=0

# Crear database
az cosmosdb sql database create \
  --account-name $COSMOS_NAME \
  --resource-group $RESOURCE_GROUP \
  --name agente-db

# Crear container para conversaciones
az cosmosdb sql container create \
  --account-name $COSMOS_NAME \
  --resource-group $RESOURCE_GROUP \
  --database-name agente-db \
  --name conversations \
  --partition-key-path "/session_id" \
  --throughput 400

# Obtener connection string
COSMOS_CONN=$(az cosmosdb keys list \
  --name $COSMOS_NAME \
  --resource-group $RESOURCE_GROUP \
  --type connection-strings \
  --query "connectionStrings[0].connectionString" -o tsv)

echo "Cosmos DB Connection: $COSMOS_CONN"
```

### 1.4 Azure Storage (para caché de datos)

```bash
STORAGE_NAME="stagente$(date +%s)"

# Crear storage account
az storage account create \
  --name $STORAGE_NAME \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION \
  --sku Standard_LRS

# Crear container para datos satelitales
az storage container create \
  --name satellite-cache \
  --account-name $STORAGE_NAME

# Crear container para datos de radar
az storage container create \
  --name radar-cache \
  --account-name $STORAGE_NAME

# Obtener connection string
STORAGE_CONN=$(az storage account show-connection-string \
  --name $STORAGE_NAME \
  --resource-group $RESOURCE_GROUP \
  --query connectionString -o tsv)

echo "Storage Connection: $STORAGE_CONN"
```

### 1.5 Application Insights

```bash
INSIGHTS_NAME="insights-agente"

# Crear Application Insights
az monitor app-insights component create \
  --app $INSIGHTS_NAME \
  --location $LOCATION \
  --resource-group $RESOURCE_GROUP \
  --application-type web

# Obtener instrumentation key
INSIGHTS_KEY=$(az monitor app-insights component show \
  --app $INSIGHTS_NAME \
  --resource-group $RESOURCE_GROUP \
  --query instrumentationKey -o tsv)

echo "Insights Key: $INSIGHTS_KEY"
```

---

## Paso 2: Containerizar la Aplicación

### 2.1 Crear Dockerfile

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY . .

# Exponer puerto
EXPOSE 8000

# Comando para ejecutar
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 2.2 Crear requirements.txt

```txt
# requirements.txt
fastapi==0.109.0
uvicorn[standard]==0.27.0
langgraph==0.0.20
langchain==0.1.0
langchain-openai==0.0.5
langchain-azure-openai==0.0.1
python-dotenv==1.0.0
azure-cosmos==4.5.1
azure-storage-blob==12.19.0
azure-monitor-opentelemetry==1.2.0
pydantic==2.5.3
httpx==0.26.0
```

### 2.3 Crear API FastAPI (main.py)

```python
# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv

# Importar tu agente LangGraph
from agente import chat, initialize_agent

load_dotenv()

app = FastAPI(
    title="Agente Conversacional API",
    version="1.0.0",
    description="API para agente con múltiples fuentes de datos"
)

# Inicializar agente al startup
@app.on_event("startup")
async def startup_event():
    initialize_agent()

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = "default"

class ChatResponse(BaseModel):
    response: str
    session_id: str
    timestamp: str

@app.get("/")
async def root():
    return {"status": "ok", "message": "Agente Conversacional API v1.0"}

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        response = chat(request.message, request.session_id)
        return ChatResponse(
            response=response,
            session_id=request.session_id,
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

### 2.4 Build y Push a Azure Container Registry

```bash
ACR_NAME="acragente$(date +%s)"

# Crear Azure Container Registry
az acr create \
  --name $ACR_NAME \
  --resource-group $RESOURCE_GROUP \
  --sku Basic \
  --admin-enabled true

# Login al registry
az acr login --name $ACR_NAME

# Build imagen
docker build -t $ACR_NAME.azurecr.io/agente-conversacional:v1.0 .

# Push imagen
docker push $ACR_NAME.azurecr.io/agente-conversacional:v1.0

echo "Container Registry: $ACR_NAME.azurecr.io"
```

---

## Paso 3: Deploy a Azure Container Apps

### 3.1 Crear Container Apps Environment

```bash
ENV_NAME="env-agente"

# Crear environment
az containerapp env create \
  --name $ENV_NAME \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION

# Vincular Application Insights
az containerapp env update \
  --name $ENV_NAME \
  --resource-group $RESOURCE_GROUP \
  --logs-destination azure-monitor \
  --instrumentation-key $INSIGHTS_KEY
```

### 3.2 Deploy Container App

```bash
APP_NAME="app-agente-conversacional"

# Obtener credenciales del ACR
ACR_USERNAME=$(az acr credential show \
  --name $ACR_NAME \
  --query username -o tsv)

ACR_PASSWORD=$(az acr credential show \
  --name $ACR_NAME \
  --query passwords[0].value -o tsv)

# Crear container app
az containerapp create \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --environment $ENV_NAME \
  --image $ACR_NAME.azurecr.io/agente-conversacional:v1.0 \
  --registry-server $ACR_NAME.azurecr.io \
  --registry-username $ACR_USERNAME \
  --registry-password $ACR_PASSWORD \
  --target-port 8000 \
  --ingress external \
  --min-replicas 1 \
  --max-replicas 10 \
  --cpu 1.0 \
  --memory 2.0Gi \
  --env-vars \
    AZURE_OPENAI_ENDPOINT=$OPENAI_ENDPOINT \
    AZURE_OPENAI_API_KEY=$OPENAI_KEY \
    AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4 \
    COSMOS_DB_CONNECTION_STRING=$COSMOS_CONN \
    STORAGE_CONNECTION_STRING=$STORAGE_CONN \
    APPLICATIONINSIGHTS_CONNECTION_STRING="InstrumentationKey=$INSIGHTS_KEY"

# Obtener URL de la app
APP_URL=$(az containerapp show \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query properties.configuration.ingress.fqdn -o tsv)

echo "App URL: https://$APP_URL"
```

---

## Paso 4: Configurar API Management (Opcional pero recomendado)

```bash
APIM_NAME="apim-agente-$(date +%s)"

# Crear API Management (tarda ~30-40 minutos)
az apim create \
  --name $APIM_NAME \
  --resource-group $RESOURCE_GROUP \
  --location $LOCATION \
  --publisher-email admin@example.com \
  --publisher-name "Agente Team" \
  --sku-name Developer

# Importar API desde OpenAPI
az apim api import \
  --path /agente \
  --resource-group $RESOURCE_GROUP \
  --service-name $APIM_NAME \
  --api-id agente-api \
  --specification-url https://$APP_URL/openapi.json \
  --specification-format OpenApi

# Configurar políticas (rate limiting, caching, etc.)
# Ver archivo apim-policies.xml
```

---

## Paso 5: Monitoreo y Alertas

### 5.1 Configurar Log Analytics Workspace

```bash
WORKSPACE_NAME="logs-agente"

# Crear workspace
az monitor log-analytics workspace create \
  --resource-group $RESOURCE_GROUP \
  --workspace-name $WORKSPACE_NAME \
  --location $LOCATION

# Vincular Container App a Log Analytics
WORKSPACE_ID=$(az monitor log-analytics workspace show \
  --resource-group $RESOURCE_GROUP \
  --workspace-name $WORKSPACE_NAME \
  --query customerId -o tsv)

WORKSPACE_KEY=$(az monitor log-analytics workspace get-shared-keys \
  --resource-group $RESOURCE_GROUP \
  --workspace-name $WORKSPACE_NAME \
  --query primarySharedKey -o tsv)
```

### 5.2 Crear Alertas

```bash
# Alerta por alta latencia
az monitor metrics alert create \
  --name "Alta Latencia Agente" \
  --resource-group $RESOURCE_GROUP \
  --scopes "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.App/containerApps/$APP_NAME" \
  --condition "avg HttpResponseTime > 3000" \
  --description "Alerta cuando latencia promedio supera 3 segundos"

# Alerta por errores
az monitor metrics alert create \
  --name "Errores HTTP 500" \
  --resource-group $RESOURCE_GROUP \
  --scopes "/subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP/providers/Microsoft.App/containerApps/$APP_NAME" \
  --condition "total Http5xx > 10" \
  --description "Alerta cuando hay más de 10 errores 500 en 5 minutos"
```

---

## Paso 6: CI/CD con GitHub Actions

### 6.1 Crear Service Principal

```bash
# Crear service principal para GitHub Actions
az ad sp create-for-rbac \
  --name "sp-github-agente" \
  --role contributor \
  --scopes /subscriptions/$(az account show --query id -o tsv)/resourceGroups/$RESOURCE_GROUP \
  --sdk-auth

# Copiar el output JSON completo y guardarlo como secret en GitHub:
# AZURE_CREDENTIALS
```

### 6.2 GitHub Actions Workflow

```yaml
# .github/workflows/deploy.yml
name: Deploy to Azure

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Azure Login
        uses: azure/login@v1
        with:
          creds: ${{ secrets.AZURE_CREDENTIALS }}

      - name: Build and push image
        run: |
          az acr build \
            --registry ${{ secrets.ACR_NAME }} \
            --image agente-conversacional:${{ github.sha }} \
            --image agente-conversacional:latest \
            .

      - name: Deploy to Container App
        run: |
          az containerapp update \
            --name ${{ secrets.APP_NAME }} \
            --resource-group ${{ secrets.RESOURCE_GROUP }} \
            --image ${{ secrets.ACR_NAME }}.azurecr.io/agente-conversacional:${{ github.sha }}
```

---

## Paso 7: Testing del Deployment

```bash
# Test básico
curl https://$APP_URL/

# Test de salud
curl https://$APP_URL/health

# Test de chat
curl -X POST https://$APP_URL/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "¿Cuál es el estado del satélite SAT-001?",
    "session_id": "test-123"
  }'
```

---

## Costos Estimados (USD/mes)

| Servicio             | Configuración               | Costo Estimado   |
| -------------------- | --------------------------- | ---------------- |
| Azure OpenAI         | GPT-4, ~1M tokens/mes       | $200-400         |
| Container Apps       | 1-10 instancias, 1vCPU, 2GB | $50-150          |
| Cosmos DB            | 400 RU/s                    | $24              |
| Storage              | 100GB + transacciones       | $10              |
| Application Insights | 5GB logs/mes                | $15              |
| API Management       | Developer tier (opcional)   | $50              |
| **Total Estimado**   |                             | **$349-649/mes** |

---

## Mantenimiento y Operaciones

### Actualizaciones

```bash
# Actualizar imagen
az containerapp update \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --image $ACR_NAME.azurecr.io/agente-conversacional:v2.0

# Escalar manualmente
az containerapp update \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --min-replicas 2 \
  --max-replicas 20
```

### Backup

```bash
# Backup Cosmos DB
az cosmosdb sql database backup create \
  --account-name $COSMOS_NAME \
  --resource-group $RESOURCE_GROUP \
  --database-name agente-db
```

### Logs

```bash
# Ver logs en tiempo real
az containerapp logs show \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --follow

# Query logs en Log Analytics
az monitor log-analytics query \
  --workspace $WORKSPACE_ID \
  --analytics-query "ContainerAppConsoleLogs_CL | where TimeGenerated > ago(1h) | limit 100"
```

---

## Troubleshooting Común

### Problema: Agente no responde

```bash
# Verificar estado
az containerapp show \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP \
  --query properties.runningStatus

# Reiniciar
az containerapp revision restart \
  --name $APP_NAME \
  --resource-group $RESOURCE_GROUP
```

### Problema: Alto costo de OpenAI

```bash
# Implementar caché de respuestas
# Ver implementación en el código del agente
```

---

**Autor**: Equipo Agente Conversacional  
**Última actualización**: Febrero 2026  
**Versión**: 1.0

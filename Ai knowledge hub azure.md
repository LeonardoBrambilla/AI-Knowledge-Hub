# 🏢 AI Knowledge Hub - Microsoft Azure Stack

## 📋 Visão Geral

Plataforma de Inteligência Artificial Generativa para empresas utilizando **Microsoft Azure Foundry**, **Azure OpenAI**, **Azure AI Search** e arquitetura multiagente.

---

## 🎯 Stack Tecnológica Adaptado para Azure

### Backend
- **Python 3.12**
- **FastAPI**
- **Pydantic**
- **Uvicorn**

### Frameworks de IA
- **LangChain** (com Azure integrations)
- **LlamaIndex** (com Azure integrations)
- **LangGraph**
- **CrewAI**
- **Azure OpenAI SDK** (em vez de OpenAI SDK)

### Serviços Azure
- **Azure OpenAI Service** - LLM e Embeddings
- **Azure AI Search** - Vector search (substitui Qdrant)
- **Azure Cognitive Services** - Processamento de documentos
- **Azure Form Recognizer** - OCR e extração de dados
- **Azure Machine Learning** - MLOps e modelos
- **Azure Database for PostgreSQL** - Dados estruturados
- **Azure Blob Storage** - Armazenamento de documentos
- **Azure Key Vault** - Gestão de secrets

### Observabilidade
- **Azure Application Insights**
- **Azure Monitor**
- **LangSmith** (opcional, integra com Azure)

### Containers & Deployment
- **Docker**
- **Azure Container Registry (ACR)**
- **Azure Container Instances (ACI)** ou **Azure App Service**
- **Azure Kubernetes Service (AKS)** (para produção)

### Autenticação
- **Azure AD / Entra ID**
- **Managed Identity**

---

## 🏗️ Arquitetura Azure

```
┌─────────────────────────────────────────────────────────────┐
│                    Cliente Web / Mobile                      │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│         Azure App Service / Container Instances             │
│                  (FastAPI Backend)                          │
└──────────────────────────┬──────────────────────────────────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
    ┌──────────┐    ┌──────────┐    ┌──────────┐
    │ LangGraph│    │ CrewAI   │    │ MCP      │
    │ Orquestrador  │ Tasks    │    │ Server   │
    └────┬─────┘    └────┬─────┘    └────┬─────┘
         │               │               │
         └───────────────┼───────────────┘
                         │
          ┌──────────────┼──────────────┐
          │              │              │
          ▼              ▼              ▼
   ┌────────────┐ ┌────────────┐ ┌────────────┐
   │  Azure     │ │  Azure     │ │  Azure     │
   │  AI Search │ │  OpenAI    │ │  Cognitive │
   │  (Vector)  │ │  (LLM)     │ │  Services  │
   └────────────┘ └────────────┘ └────────────┘
          │
          ▼
   ┌────────────┐
   │  Azure     │
   │  Blob      │
   │  Storage   │
   └────────────┘
          │
          ▼
   ┌────────────┐
   │ PostgreSQL │
   │  (Azure)   │
   └────────────┘
```

---

## 📊 Fluxo da Aplicação

```
1. Usuário pergunta: "Qual a política de férias?"
   │
   ▼
2. FastAPI recebe a requisição
   │
   ▼
3. LangGraph Orquestrador processa
   │
   ├─ Planner Agent: "Preciso consultar documentos RH"
   │
   ├─ Router Agent: Direciona para AI Search
   │
   ▼
4. Azure AI Search recupera documentos relevantes
   │
   ├─ Busca vetorial (embeddings Azure OpenAI)
   ├─ Busca semântica
   │
   ▼
5. Azure OpenAI processa contexto + pergunta
   │
   ▼
6. Avaliação automática (RAGAS)
   │
   ▼
7. Resposta entregue com confiança
```

---

## 🔧 Funcionalidades Adaptadas para Azure

### 1. Upload de Documentos
```
Upload (PDF, DOCX, TXT, Markdown, HTML)
   │
   ▼
Azure Blob Storage (armazenamento)
   │
   ▼
Azure Form Recognizer (se PDF/Imagem)
   │
   ▼
Indexação no Azure AI Search
```

### 2. Indexação com Azure
- **Azure Document Intelligence** (ex-Form Recognizer)
- **Leitura** e **chunking** com LlamaIndex
- **Embeddings** via Azure OpenAI (`text-embedding-3-small`)
- **Persistência** no Azure AI Search

### 3. RAG Pipeline com Azure
```python
# Pseudocódigo
from langchain_openai import AzureOpenAIEmbeddings, AzureChatOpenAI
from langchain.vectorstores.azuresearch import AzureSearch

# Embeddings Azure
embeddings = AzureOpenAIEmbeddings(
    model="text-embedding-3-small",
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_KEY
)

# Vector Store
vectorstore = AzureSearch(
    azure_search_endpoint=SEARCH_ENDPOINT,
    azure_search_key=SEARCH_KEY,
    index_name="documents"
)

# LLM
llm = AzureChatOpenAI(
    deployment_name="gpt-4",
    azure_endpoint=AZURE_OPENAI_ENDPOINT,
    api_key=AZURE_OPENAI_KEY
)

# RAG Chain
rag_chain = {
    "context": vectorstore.as_retriever() | format_docs,
    "question": RunnablePassthrough()
} | prompt | llm | output_parser
```

### 4. Sistema Multiagente (LangGraph + CrewAI)
- **Planner Agent**: Planeja quais fontes consultar
- **Retriever Agent**: Consulta Azure AI Search
- **Answer Agent**: Gera resposta com Azure OpenAI
- **Critic Agent**: Avalia qualidade
- **Final Agent**: Entrega resposta

### 5. MCP Server com Azure Tools
```python
# Ferramentas disponíveis via MCP:
- search_azure_documents
- list_azure_blobs
- get_document_from_storage
- azure_openai_completion
- azure_form_recognizer
- azure_search_index_stats
- company_directory
```

### 6. Avaliação Automática
- **RAGAS** para avaliar:
  - Faithfulness
  - Answer Relevancy
  - Context Precision
  - Context Recall
- **Logs** no Azure Application Insights

---

## 📁 Estrutura do Projeto

```
ai-knowledge-hub/
│
├── app/
│   ├── main.py
│   ├── config/
│   │   ├── settings.py
│   │   ├── azure_config.py
│   │   └── prompts.py
│   │
│   ├── api/
│   │   ├── routes.py
│   │   ├── schemas.py
│   │   └── dependencies.py
│   │
│   ├── agents/
│   │   ├── planner.py
│   │   ├── critic.py
│   │   ├── retriever.py
│   │   ├── writer.py
│   │   └── graph.py
│   │
│   ├── crew/
│   │   ├── crew.py
│   │   └── tasks.py
│   │
│   ├── tools/
│   │   ├── mcp_server.py
│   │   ├── azure_tools.py
│   │   └── search_tools.py
│   │
│   ├── rag/
│   │   ├── ingestion.py
│   │   ├── retriever.py
│   │   ├── embeddings.py
│   │   └── prompts.py
│   │
│   ├── evaluation/
│   │   ├── ragas.py
│   │   └── metrics.py
│   │
│   └── db/
│       ├── postgres.py
│       └── azure_search.py
│
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
│
├── infrastructure/
│   ├── terraform/ (IaC para Azure)
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   └── outputs.tf
│   │
│   └── bicep/ (alternativa: ARM templates)
│
├── tests/
│   ├── test_retriever.py
│   ├── test_agents.py
│   ├── test_api.py
│   └── test_ragas.py
│
├── .env.example
├── requirements.txt
├── README.md
└── docker-compose.yml
```

---

## 🔐 Variáveis de Ambiente (.env)

```env
# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://<seu-recurso>.openai.azure.com/
AZURE_OPENAI_API_KEY=<sua-chave>
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Azure AI Search
AZURE_SEARCH_ENDPOINT=https://<seu-search>.search.windows.net
AZURE_SEARCH_ADMIN_KEY=<sua-chave>
AZURE_SEARCH_INDEX_NAME=documents

# Azure Cognitive Services
AZURE_FORM_RECOGNIZER_ENDPOINT=https://<seu-recurso>.cognitiveservices.azure.com/
AZURE_FORM_RECOGNIZER_KEY=<sua-chave>

# Azure Storage
AZURE_STORAGE_ACCOUNT_NAME=<sua-conta>
AZURE_STORAGE_ACCOUNT_KEY=<sua-chave>
AZURE_STORAGE_CONTAINER=documents

# PostgreSQL
DATABASE_URL=postgresql://user:password@<seu-servidor>.postgres.database.azure.com/dbname
POSTGRES_USER=azureuser
POSTGRES_PASSWORD=<senha>

# Azure Key Vault (opcional)
AZURE_KEYVAULT_ENDPOINT=https://<seu-vault>.vault.azure.net/

# Application Insights
APPINSIGHTS_INSTRUMENTATION_KEY=<sua-chave>

# FastAPI
API_PORT=8000
API_HOST=0.0.0.0

# Logging
LOG_LEVEL=INFO
```

---

## 🚀 Passo a Passo de Implementação

### Fase 1: Preparação Azure
1. **Criar Resource Group**
   ```bash
   az group create --name ai-knowledge-hub --location eastus
   ```

2. **Criar Azure OpenAI**
   ```bash
   az cognitiveservices account create \
     --name ai-knowledge-openai \
     --resource-group ai-knowledge-hub \
     --kind OpenAI \
     --sku S0 \
     --location eastus
   ```

3. **Criar Azure AI Search**
   ```bash
   az search service create \
     --name ai-knowledge-search \
     --resource-group ai-knowledge-hub \
     --sku basic
   ```

4. **Criar PostgreSQL**
   ```bash
   az postgres server create \
     --name ai-knowledge-db \
     --resource-group ai-knowledge-hub \
     --sku-name B_Gen5_2 \
     --storage-size 51200 \
     --admin-user azureuser \
     --admin-password <senha-segura>
   ```

5. **Criar Storage Account**
   ```bash
   az storage account create \
     --name aiknowledgestorage \
     --resource-group ai-knowledge-hub \
     --kind StorageV2
   ```

### Fase 2: Backend Development
1. Configurar FastAPI
2. Integrar Azure SDKs
3. Implementar RAG com Azure AI Search
4. Criar agentes com LangGraph
5. Implementar MCP Server

### Fase 3: Containerização
1. Docker build
2. Push para Azure Container Registry
3. Deploy em Azure Container Instances ou App Service

### Fase 4: Produção
1. Deploy em Azure Kubernetes Service (AKS)
2. Application Insights para monitoramento
3. Azure DevOps para CI/CD

---

## 📦 Dependências Python

```txt
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
pydantic-settings==2.1.0

# Azure
azure-openai==1.3.0
azure-search-documents==11.4.0
azure-storage-blob==12.19.0
azure-identity==1.14.0
azure-keyvault-secrets==4.4.0

# LangChain e LlamaIndex
langchain==0.1.0
langchain-openai==0.0.2
langchain-community==0.0.10
llama-index==0.9.0
llama-index-llms-azure-openai==0.1.0

# Agentes
langgraph==0.0.20
crewai==0.1.0

# Vector e Database
sqlalchemy==2.0.23
psycopg2-binary==2.9.9

# Avaliação
ragas==0.1.6

# Observabilidade
opentelemetry-api==1.21.0
opentelemetry-sdk==1.21.0
azure-monitor-opentelemetry==1.1.0

# MCP
mcp==0.1.0

# Utilities
python-dotenv==1.0.0
requests==2.31.0
python-multipart==0.0.6
```

---

## 🛠️ Exemplo de Código: RAG com Azure

```python
# app/rag/retriever.py
from langchain_openai import AzureOpenAIEmbeddings, AzureChatOpenAI
from langchain.vectorstores.azuresearch import AzureSearch
from langchain.schema import Document
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
import os
from dotenv import load_dotenv

load_dotenv()

class AzureRAGRetriever:
    def __init__(self):
        # Inicializar embeddings
        self.embeddings = AzureOpenAIEmbeddings(
            model="text-embedding-3-small",
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION")
        )
        
        # Inicializar Azure AI Search
        self.vectorstore = AzureSearch(
            azure_search_endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
            azure_search_key=os.getenv("AZURE_SEARCH_ADMIN_KEY"),
            index_name=os.getenv("AZURE_SEARCH_INDEX_NAME"),
            embedding_function=self.embeddings.embed_query
        )
        
        # Inicializar LLM
        self.llm = AzureChatOpenAI(
            deployment_name="gpt-4",
            azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
            api_key=os.getenv("AZURE_OPENAI_API_KEY"),
            api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
            temperature=0.7
        )
    
    def format_docs(self, docs: list[Document]) -> str:
        return "\n\n".join(doc.page_content for doc in docs)
    
    def create_rag_chain(self):
        retriever = self.vectorstore.as_retriever(
            search_type="hybrid",
            search_kwargs={"k": 5}
        )
        
        prompt_template = """Use o seguinte contexto para responder a pergunta.
Se não souber a resposta, diga que não sabe.

Contexto:
{context}

Pergunta: {question}

Resposta:"""
        
        from langchain.prompts import PromptTemplate
        prompt = PromptTemplate.from_template(prompt_template)
        
        rag_chain = (
            {
                "context": retriever | self.format_docs,
                "question": RunnablePassthrough()
            }
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        return rag_chain
    
    def query(self, question: str) -> str:
        rag_chain = self.create_rag_chain()
        return rag_chain.invoke(question)

# Uso
if __name__ == "__main__":
    retriever = AzureRAGRetriever()
    response = retriever.query("Qual a política de férias?")
    print(response)
```

---

## 🤖 Exemplo: Agente com LangGraph e Azure

```python
# app/agents/graph.py
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage
from typing import TypedDict
from app.rag.retriever import AzureRAGRetriever
import json

class AgentState(TypedDict):
    question: str
    context: str
    response: str
    confidence: float
    messages: list[BaseMessage]

def planner_node(state: AgentState):
    """Planner identifica o tipo de pergunta"""
    plan = {
        "action": "retrieve_documents",
        "source": "internal_documents"
    }
    state["messages"].append({
        "role": "system",
        "content": f"Plano: {json.dumps(plan)}"
    })
    return state

def retriever_node(state: AgentState):
    """Retriever consulta Azure AI Search"""
    retriever = AzureRAGRetriever()
    docs = retriever.vectorstore.similarity_search(state["question"], k=5)
    state["context"] = "\n\n".join([d.page_content for d in docs])
    return state

def answer_node(state: AgentState):
    """Answer gera resposta com Azure OpenAI"""
    retriever = AzureRAGRetriever()
    rag_chain = retriever.create_rag_chain()
    response = rag_chain.invoke(state["question"])
    state["response"] = response
    state["confidence"] = 0.85  # Placeholder
    return state

def critic_node(state: AgentState):
    """Critic avalia a resposta"""
    # Aqui você implementaria RAGAS
    return state

# Construir graph
def create_agent_graph():
    graph = StateGraph(AgentState)
    
    graph.add_node("planner", planner_node)
    graph.add_node("retriever", retriever_node)
    graph.add_node("answer", answer_node)
    graph.add_node("critic", critic_node)
    
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "retriever")
    graph.add_edge("retriever", "answer")
    graph.add_edge("answer", "critic")
    graph.add_edge("critic", END)
    
    return graph.compile()

# Uso
if __name__ == "__main__":
    agent = create_agent_graph()
    result = agent.invoke({
        "question": "Qual a política de férias?",
        "context": "",
        "response": "",
        "confidence": 0.0,
        "messages": []
    })
    print(f"Resposta: {result['response']}")
    print(f"Confiança: {result['confidence']}")
```

---

## 🐳 Docker & Azure Container Registry

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar aplicação
COPY app ./app
COPY .env .

# Expor porta
EXPOSE 8000

# Comando de inicialização
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  fastapi:
    build:
      context: .
      dockerfile: docker/Dockerfile
    ports:
      - "8000:8000"
    environment:
      - AZURE_OPENAI_ENDPOINT=${AZURE_OPENAI_ENDPOINT}
      - AZURE_OPENAI_API_KEY=${AZURE_OPENAI_API_KEY}
      - DATABASE_URL=${DATABASE_URL}
    depends_on:
      - postgres
    networks:
      - app-network

  postgres:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=${POSTGRES_USER}
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
      - POSTGRES_DB=knowledge_hub
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - app-network

volumes:
  postgres_data:

networks:
  app-network:
```

---

## 📊 API Endpoints

```python
# app/api/routes.py
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse
from app.rag.retriever import AzureRAGRetriever
from app.agents.graph import create_agent_graph
import io

app = FastAPI(title="AI Knowledge Hub - Azure")

retriever = AzureRAGRetriever()
agent = create_agent_graph()

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload documento para Azure Blob Storage"""
    # Implementar upload e indexação
    pass

@app.post("/chat")
async def chat(question: str):
    """Processar pergunta com agentes"""
    result = agent.invoke({
        "question": question,
        "context": "",
        "response": "",
        "confidence": 0.0,
        "messages": []
    })
    return {"response": result["response"], "confidence": result["confidence"]}

@app.get("/documents")
async def list_documents():
    """Listar documentos indexados"""
    pass

@app.delete("/documents/{doc_id}")
async def delete_document(doc_id: str):
    """Deletar documento"""
    pass

@app.post("/evaluate")
async def evaluate():
    """Executar avaliação RAGAS"""
    pass

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

---

## 🚢 Deploy em Azure App Service

```bash
# Criar App Service Plan
az appservice plan create \
  --name ai-knowledge-plan \
  --resource-group ai-knowledge-hub \
  --sku B1 --is-linux

# Criar App Service
az webapp create \
  --resource-group ai-knowledge-hub \
  --plan ai-knowledge-plan \
  --name ai-knowledge-app \
  --deployment-container-image-name <seu-acr>.azurecr.io/ai-knowledge-hub:latest

# Deploy
az webapp deployment container config \
  --name ai-knowledge-app \
  --resource-group ai-knowledge-hub \
  --enable-cd true

# Configurar variáveis de ambiente
az webapp config appsettings set \
  --resource-group ai-knowledge-hub \
  --name ai-knowledge-app \
  --settings \
    AZURE_OPENAI_ENDPOINT=$AZURE_OPENAI_ENDPOINT \
    AZURE_OPENAI_API_KEY=$AZURE_OPENAI_API_KEY \
    DATABASE_URL=$DATABASE_URL
```

---

## ✅ Checklist de Implementação

- [ ] Criar Azure resource group
- [ ] Provisionar Azure OpenAI
- [ ] Provisionar Azure AI Search
- [ ] Provisionar PostgreSQL
- [ ] Provisionar Azure Storage
- [ ] Configurar Key Vault
- [ ] Desenvolver FastAPI backend
- [ ] Implementar RAG com Azure
- [ ] Criar agentes com LangGraph
- [ ] Implementar MCP server
- [ ] Configurar RAGAS
- [ ] Criar Docker image
- [ ] Push para Azure Container Registry
- [ ] Deploy em App Service / AKS
- [ ] Configurar Application Insights
- [ ] Setup CI/CD com Azure DevOps

---

## 📚 Recursos Microsoft

- [Azure OpenAI Service](https://learn.microsoft.com/azure/cognitive-services/openai/)
- [Azure AI Search](https://learn.microsoft.com/azure/search/)
- [LangChain Azure Integration](https://python.langchain.com/docs/integrations/providers/azure_openai)
- [Azure SDK for Python](https://github.com/Azure/azure-sdk-for-python)
- [Azure Machine Learning](https://learn.microsoft.com/azure/machine-learning/)

---

## 🎓 Objetivo de Aprendizado

Ao concluir este projeto com Azure, você dominará:
- ✅ Azure OpenAI Service
- ✅ Azure AI Search (Vector Search)
- ✅ Azure Cognitive Services
- ✅ LangChain com Azure integrations
- ✅ LlamaIndex com Azure
- ✅ LangGraph para orquestração
- ✅ Docker e Azure Container Registry
- ✅ Azure App Service / AKS deployment
- ✅ Application Insights
- ✅ Arquitetura de RAG com Azure
- ✅ Sistemas multiagente
- ✅ Production-ready LLM applications
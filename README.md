# AI Knowledge Hub

## Visão Geral

O AI Knowledge Hub é uma plataforma de Inteligência Artificial Generativa para empresas, desenvolvida para responder perguntas utilizando documentos internos através de RAG (Retrieval-Augmented Generation) e um sistema multiagente capaz de planejar tarefas, consultar diferentes fontes de informação e executar ações utilizando o protocolo MCP (Model Context Protocol).

O projeto foi desenvolvido com foco em arquitetura moderna de aplicações LLM e demonstra conhecimentos em LangChain, LlamaIndex, LangGraph, CrewAI, MCP, Vector Databases e avaliação automática utilizando RAGAS.

---

# Objetivos

O sistema deverá ser capaz de:

* conversar com milhares de documentos da empresa;
* responder utilizando apenas informações confiáveis;
* consultar múltiplas bases de conhecimento;
* utilizar agentes especializados;
* conectar ferramentas externas via MCP;
* avaliar automaticamente a qualidade das respostas;
* possuir arquitetura pronta para produção.

---

# Stack Tecnológica

## Backend

Python 3.12

FastAPI

Pydantic

Uvicorn

---

## Frameworks de IA

LangChain

LlamaIndex

LangGraph

CrewAI

OpenAI SDK

---

## Banco Vetorial

Qdrant

---

## Banco de Dados

PostgreSQL

---

## Avaliação

RAGAS

DeepEval (opcional)

---

## Observabilidade

LangSmith

OpenTelemetry

---

## Containers

Docker

Docker Compose

---

# Arquitetura

Cliente

↓

FastAPI

↓

Orquestrador (LangGraph)

↓

Planner Agent

↓

Router Agent

↓

Especialistas

* RH
* Financeiro
* Jurídico
* Documentos

↓

Ferramentas MCP

↓

RAG

↓

Qdrant

↓

OpenAI

---

# Fluxo da aplicação

Usuário pergunta:

"Qual a política de férias?"

↓

Planner identifica:

Necessário consultar documentos.

↓

Retriever recupera documentos.

↓

Documentos enviados para LLM.

↓

Resposta gerada.

↓

RAGAS avalia:

* Faithfulness
* Relevância
* Precisão

↓

Resposta entregue.

---

# Funcionalidades

## 1 Upload de documentos

Aceitar:

PDF

DOCX

TXT

Markdown

HTML

---

## 2 Indexação

Utilizar LlamaIndex.

Realizar:

Leitura

Chunking

Embeddings

Indexação

Persistência no Qdrant.

---

## 3 RAG

Construir pipeline utilizando LangChain.

Possuir:

Retriever

Prompt

Contexto

LLM

Parser

---

## 4 Sistema Multiagente

Implementar utilizando LangGraph.

Agentes:

### Planner

Recebe pergunta.

Decide quais agentes executar.

---

### Retriever

Consulta banco vetorial.

---

### Answer Agent

Gera resposta.

---

### Critic Agent

Analisa:

Alucinação

Resposta incompleta

Baixa confiança

---

### Final Agent

Entrega resposta.

---

# CrewAI

Criar uma Crew composta por:

Researcher

Document Analyst

Writer

Reviewer

Utilizar CrewAI para tarefas longas como:

"Gere um relatório sobre contratos vencendo nos próximos 90 dias."

---

# MCP

Implementar servidor MCP.

Ferramentas disponíveis:

search_documents

list_files

get_file

current_datetime

weather

calculator

company_directory

Todas acessíveis pelos agentes.

---

# Vector Database

Utilizar Qdrant.

Coleções:

documents

contracts

manuals

faq

---

# Embeddings

text-embedding-3-small

Permitir troca via configuração.

---

# Chunking

Implementar:

Recursive Chunking

Semantic Chunking

Sliding Window

Comparar desempenho.

---

# Prompt Engineering

Criar prompts separados para:

Planner

Retriever

Answer

Critic

Reviewer

---

# Avaliação

Implementar RAGAS.

Avaliar automaticamente:

Faithfulness

Answer Relevancy

Context Precision

Context Recall

Gerar dashboard.

---

# API

POST /upload

Envia documento.

---

POST /chat

Realiza pergunta.

---

GET /documents

Lista documentos.

---

DELETE /documents/{id}

Remove documento.

---

POST /evaluate

Executa avaliação RAGAS.

---

POST /agent/report

Executa CrewAI.

---

# Estrutura do projeto

app/

api/

agents/

planner.py

critic.py

retriever.py

writer.py

graph.py

crew/

crew.py

tasks.py

tools/

mcp_server.py

mcp_client.py

rag/

ingestion.py

retriever.py

embeddings.py

prompts.py

evaluation/

ragas.py

deepeval.py

db/

postgres.py

qdrant.py

config/

main.py

---

# Interface

Dashboard Web

Chat

Upload

Documentos

Logs

Avaliações

Agentes ativos

Latência

Tokens

---

# Docker

Criar docker-compose contendo:

FastAPI

Qdrant

PostgreSQL

LangSmith

---

# Testes

Criar testes para:

Retriever

Agentes

MCP

API

RAG

Avaliação

---

# Extras

Adicionar:

Cache Redis

Streaming de respostas

Memória conversacional

Histórico de chats

Autenticação JWT

Rate Limit

RBAC

---

# Critérios de qualidade

Utilizar arquitetura limpa.

Seguir princípios SOLID.

Código tipado.

Cobertura de testes superior a 80%.

Documentação em Markdown.

Logs estruturados.

---

# README

O README deverá conter:

Descrição

Arquitetura

Tecnologias

Fluxo

Como executar

Variáveis de ambiente

Exemplos de uso

Capturas de tela

Roadmap

Licença

---

# Objetivo de aprendizado

Ao concluir este projeto, o desenvolvedor terá praticado:

* LangChain
* LlamaIndex
* LangGraph
* CrewAI
* MCP
* Qdrant
* OpenAI API
* RAG
* Agentes
* Vector Databases
* Prompt Engineering
* RAGAS
* FastAPI
* Docker
* Arquitetura de aplicações LLM
* Desenvolvimento de sistemas de IA Generativa próximos ao ambiente de produção.

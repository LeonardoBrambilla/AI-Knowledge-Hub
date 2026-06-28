from fastapi import APIRouter, File, UploadFile, HTTPException
from pydantic import BaseModel
from app.rag.retriever import AzureRAGChain
from app.agents.graph import AzureAgentGraph
from app.rag.ingestion import AzureDocumentIngestion
from langchain_core.messages import HumanMessage
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Models
class ChatRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    response: str
    confidence: float
    sources: list[str]

# Instâncias
rag = AzureRAGChain()
agent_graph = AzureAgentGraph()
ingestion = AzureDocumentIngestion()

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Processar pergunta com agentes"""
    try:
        compiled_graph = agent_graph.create_graph()
        
        initial_state = {
            "question": request.question,
            "context": "",
            "response": "",
            "confidence": 0.0,
            "messages": [HumanMessage(content=request.question)],
            "intermediate_steps": []
        }
        
        result = compiled_graph.invoke(initial_state)
        
        return ChatResponse(
            response=result["response"],
            confidence=result["confidence"],
            sources=[]
        )
    
    except Exception as e:
        logger.error(f"Erro ao processar pergunta: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload de documento"""
    try:
        # Salvar temporariamente
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as f:
            f.write(await file.read())
        
        # Ingerir
        documents = await ingestion.ingest_documents([temp_path])
        
        # Embeddings
        embeddings = rag.embeddings.embed_documents(
            [doc.text for doc in documents]
        )
        
        # Indexar
        rag.vector_store.index_documents(documents, embeddings)
        
        return {
            "status": "success",
            "message": f"Documento '{file.filename}' processado",
            "documents_count": len(documents)
        }
    
    except Exception as e:
        logger.error(f"Erro ao fazer upload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/documents")
async def list_documents():
    """Listar documentos indexados"""
    return {"status": "implemented"}
from langchain_openai import AzureOpenAIEmbeddings
from app.config.settings import settings
import logging

logger = logging.getLogger(__name__)

class AzureEmbeddingsManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AzureEmbeddingsManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if hasattr(self, "_initialized"):
            return
        
        self.embeddings = AzureOpenAIEmbeddings(
            model="text-embedding-3-small",
            azure_endpoint=settings.azure_openai_endpoint,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version
        )
        
        self._initialized = True
        logger.info("Azure Embeddings inicializado")
    
    def embed_query(self, text: str) -> list[float]:
        """Embeddings para query"""
        return self.embeddings.embed_query(text)
    
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Embeddings para documentos"""
        return self.embeddings.embed_documents(texts)

# Singleton
embeddings_manager = AzureEmbeddingsManager()
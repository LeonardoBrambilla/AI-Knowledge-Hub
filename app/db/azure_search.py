from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch
)
from azure.core.credentials import AzureKeyCredential
from llama_index.core import Document
import logging
import json

logger = logging.getLogger(__name__)

class AzureAISearchVectorStore:
    def __init__(self, endpoint: str, api_key: str, index_name: str):
        self.endpoint = endpoint
        self.api_key = api_key
        self.index_name = index_name
        
        self.index_client = SearchIndexClient(
            endpoint=endpoint,
            credential=AzureKeyCredential(api_key)
        )
        self.search_client = SearchClient(
            endpoint=endpoint,
            index_name=index_name,
            credential=AzureKeyCredential(api_key)
        )
    
    def create_index(self, dimensions: int = 1536):
        """Criar índice com suporte a busca vetorial"""
        
        fields = [
            SimpleField(
                name="id",
                type=SearchFieldDataType.String,
                key=True
            ),
            SearchableField(
                name="content",
                type=SearchFieldDataType.String,
                searchable=True,
                retrievable=True
            ),
            SearchField(
                name="content_vector",
                type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                searchable=True,
                vector_search_dimensions=dimensions,
                vector_search_profile_name="my-vector-config"
            ),
            SearchableField(
                name="source",
                type=SearchFieldDataType.String,
                retrievable=True
            ),
            SimpleField(
                name="metadata",
                type=SearchFieldDataType.String,
                retrievable=True
            ),
            SimpleField(
                name="created_at",
                type=SearchFieldDataType.DateTimeOffset,
                retrievable=True
            ),
        ]
        
        # Vector search configuration
        vector_search = VectorSearch(
            algorithms=[
                HnswAlgorithmConfiguration(name="my-hnsw")
            ],
            profiles=[
                VectorSearchProfile(
                    name="my-vector-config",
                    algorithm_configuration_name="my-hnsw"
                )
            ]
        )
        
        # Semantic search configuration
        semantic_config = SemanticConfiguration(
            name="my-semantic-config",
            prioritized_fields=SemanticPrioritizedFields(
                content_fields=[SemanticField(field_name="content")]
            )
        )
        
        semantic_search = SemanticSearch(
            configurations=[semantic_config]
        )
        
        # Criar índice
        index = SearchIndex(
            name=self.index_name,
            fields=fields,
            vector_search=vector_search,
            semantic_search=semantic_search
        )
        
        try:
            self.index_client.create_index(index)
            logger.info(f"Índice '{self.index_name}' criado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao criar índice: {str(e)}")
    
    def index_documents(self, documents: list[Document], embeddings: list[list[float]]):
        """Indexar documentos com embeddings"""
        
        search_documents = []
        
        for doc, embedding in zip(documents, embeddings):
            search_doc = {
                "id": doc.doc_id or str(len(search_documents)),
                "content": doc.text[:2000],  # Limitar tamanho
                "content_vector": embedding,
                "source": doc.metadata.get("source", "unknown"),
                "metadata": json.dumps(doc.metadata),
                "created_at": doc.metadata.get("created_at", "")
            }
            search_documents.append(search_doc)
        
        try:
            result = self.search_client.upload_documents(search_documents)
            logger.info(f"{len(result)} documentos indexados")
            return result
        except Exception as e:
            logger.error(f"Erro ao indexar: {str(e)}")
    
    def search(
        self,
        query_vector: list[float],
        top_k: int = 5
    ) -> list[dict]:
        """Busca vetorial"""
        
        results = self.search_client.search(
            search_text="",
            vector_queries=[{
                "vector": query_vector,
                "k": top_k,
                "fields": "content_vector"
            }]
        )
        
        documents = []
        for result in results:
            documents.append({
                "id": result["id"],
                "content": result["content"],
                "source": result["source"],
                "score": result["@search.score"]
            })
        
        return documents
    
    def hybrid_search(
        self,
        query: str,
        query_vector: list[float],
        top_k: int = 5
    ) -> list[dict]:
        """Busca híbrida (texto + vetor)"""
        
        results = self.search_client.search(
            search_text=query,
            vector_queries=[{
                "vector": query_vector,
                "k": top_k,
                "fields": "content_vector"
            }],
            top=top_k
        )
        
        documents = []
        for result in results:
            documents.append({
                "id": result["id"],
                "content": result["content"],
                "source": result["source"],
                "score": result["@search.score"]
            })
        
        return documents

# Uso
if __name__ == "__main__":
    from app.config.settings import settings
    
    store = AzureAISearchVectorStore(
        endpoint=settings.azure_search_endpoint,
        api_key=settings.azure_search_admin_key,
        index_name=settings.azure_search_index_name
    )
    
    # store.create_index()
    # results = store.hybrid_search("policy", embedding_vector)
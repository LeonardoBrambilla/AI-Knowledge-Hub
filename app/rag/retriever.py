from langchain_openai import AzureChatOpenAI, AzureOpenAIEmbeddings
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_core.output_parsers import StrOutputParser
from langchain.prompts import PromptTemplate
from app.config.settings import settings
from app.db.azure_search import AzureAISearchVectorStore
from app.rag.embeddings import embeddings_manager
import logging

logger = logging.getLogger(__name__)

class AzureRAGChain:
    def __init__(self):
        # LLM
        self.llm = AzureChatOpenAI(
            deployment_name="gpt-4",
            azure_endpoint=settings.azure_openai_endpoint,
            api_key=settings.azure_openai_api_key,
            api_version=settings.azure_openai_api_version,
            temperature=0.7,
            max_tokens=2048
        )
        
        # Vector Store
        self.vector_store = AzureAISearchVectorStore(
            endpoint=settings.azure_search_endpoint,
            api_key=settings.azure_search_admin_key,
            index_name=settings.azure_search_index_name
        )
        
        # Embeddings
        self.embeddings = embeddings_manager
        
        # Prompt
        self.prompt_template = """Você é um assistente de IA especializado em responder perguntas sobre documentos internos da empresa.

Use APENAS as informações fornecidas no contexto. Se não encontrar a resposta, diga que não sabe.

Contexto:
{context}

Pergunta: {question}

Resposta detalhada:"""
        
        self.prompt = PromptTemplate.from_template(self.prompt_template)
    
    def _format_docs(self, docs: list[dict]) -> str:
        """Formatar documentos recuperados"""
        formatted = []
        for doc in docs:
            formatted.append(
                f"Fonte: {doc['source']}\n"
                f"Conteúdo: {doc['content']}\n"
                f"Score: {doc['score']:.3f}"
            )
        return "\n\n---\n\n".join(formatted)
    
    def _retrieve_documents(self, query: str) -> str:
        """Recuperar documentos relevantes"""
        # Embeddings da query
        query_embedding = self.embeddings.embed_query(query)
        
        # Busca híbrida
        docs = self.vector_store.hybrid_search(
            query=query,
            query_vector=query_embedding,
            top_k=5
        )
        
        return self._format_docs(docs)
    
    def create_chain(self):
        """Criar RAG chain"""
        rag_chain = (
            {
                "context": RunnableLambda(self._retrieve_documents),
                "question": RunnablePassthrough()
            }
            | self.prompt
            | self.llm
            | StrOutputParser()
        )
        
        return rag_chain
    
    def query(self, question: str) -> str:
        """Processar pergunta"""
        chain = self.create_chain()
        
        try:
            response = chain.invoke(question)
            logger.info(f"Pergunta processada: {question[:50]}...")
            return response
        except Exception as e:
            logger.error(f"Erro ao processar pergunta: {str(e)}")
            return "Desculpe, ocorreu um erro ao processar sua pergunta."

# Uso
if __name__ == "__main__":
    rag = AzureRAGChain()
    response = rag.query("Qual a política de férias?")
    print(response)
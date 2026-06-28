from llama_index.core import SimpleDirectoryReader, Document
from llama_index.core.node_parser import SimpleNodeParser
from llama_index.core.extractors import (
    SummaryExtractor,
    QuestionsExtractor,
    TitleExtractor
)
from azure.storage.blob import BlobServiceClient
from azure.ai.formrecognizer import DocumentAnalysisClient
from azure.core.credentials import AzureKeyCredential
import os
from pathlib import Path
from app.config.settings import settings
import logging

logger = logging.getLogger(__name__)

class AzureDocumentIngestion:
    def __init__(self):
        # Inicializar blob storage
        self.blob_client = BlobServiceClient.from_connection_string(
            f"DefaultEndpointsProtocol=https;"
            f"AccountName={settings.azure_storage_account_name};"
            f"AccountKey={settings.azure_storage_account_key};"
            f"EndpointSuffix=core.windows.net"
        )
        
        # Inicializar Form Recognizer
        if settings.azure_form_recognizer_endpoint:
            self.form_recognizer = DocumentAnalysisClient(
                endpoint=settings.azure_form_recognizer_endpoint,
                credential=AzureKeyCredential(settings.azure_form_recognizer_key)
            )
    
    async def upload_to_blob(self, file_path: str, blob_name: str) -> str:
        """Upload arquivo para Azure Blob Storage"""
        container_client = self.blob_client.get_container_client(
            settings.azure_storage_container
        )
        
        with open(file_path, "rb") as data:
            blob_client = container_client.upload_blob(
                name=blob_name,
                data=data,
                overwrite=True
            )
            logger.info(f"Arquivo {blob_name} enviado para Blob Storage")
            return blob_client.url
    
    async def extract_text_from_pdf(self, file_path: str) -> str:
        """Extrair texto de PDF usando Form Recognizer"""
        if not self.form_recognizer:
            logger.warning("Form Recognizer não configurado")
            return ""
        
        with open(file_path, "rb") as f:
            poller = self.form_recognizer.begin_analyze_document(
                "prebuilt-document",
                document=f
            )
            result = poller.result()
        
        text = result.content
        logger.info(f"Texto extraído: {len(text)} caracteres")
        return text
    
    def chunk_documents(
        self,
        documents: list[Document],
        chunk_size: int = 1024,
        chunk_overlap: int = 20
    ) -> list:
        """Chunking de documentos com extractors"""
        
        node_parser = SimpleNodeParser.from_defaults(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        
        # Aplicar extractors
        extractors = [
            TitleExtractor(nodes=5),
            QuestionsExtractor(questions_per_chunk=2),
            SummaryExtractor(summaries=["prev", "self"]),
        ]
        
        nodes = node_parser.get_nodes_from_documents(documents)
        
        for extractor in extractors:
            nodes = extractor.extract(nodes)
        
        logger.info(f"Total de nodes criados: {len(nodes)}")
        return nodes
    
    async def ingest_documents(
        self,
        file_paths: list[str]
    ) -> list[Document]:
        """Ingerir múltiplos documentos"""
        documents = []
        
        for file_path in file_paths:
            path = Path(file_path)
            
            try:
                # Upload para Blob
                blob_name = f"documents/{path.name}"
                url = await self.upload_to_blob(file_path, blob_name)
                
                # Extrair texto
                if path.suffix.lower() == ".pdf":
                    text = await self.extract_text_from_pdf(file_path)
                else:
                    reader = SimpleDirectoryReader(
                        input_files=[file_path]
                    )
                    docs = reader.load_data()
                    text = "\n".join([d.text for d in docs])
                
                # Criar documento
                doc = Document(
                    text=text,
                    metadata={
                        "source": blob_name,
                        "url": url,
                        "file_type": path.suffix
                    }
                )
                documents.append(doc)
                logger.info(f"Documento ingerido: {path.name}")
                
            except Exception as e:
                logger.error(f"Erro ao ingerir {file_path}: {str(e)}")
        
        return documents

# Uso
if __name__ == "__main__":
    ingestion = AzureDocumentIngestion()
    # documents = asyncio.run(
    #     ingestion.ingest_documents(["/path/to/doc.pdf"])
    # )
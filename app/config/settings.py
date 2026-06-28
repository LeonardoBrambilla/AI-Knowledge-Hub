from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Azure OpenAI
    azure_openai_endpoint: str
    azure_openai_api_key: str
    azure_openai_api_version: str = "2024-02-15-preview"
    
    # Azure AI Search
    azure_search_endpoint: str
    azure_search_admin_key: str
    azure_search_index_name: str = "documents"
    
    # Azure Storage
    azure_storage_account_name: str
    azure_storage_account_key: str
    azure_storage_container: str = "documents"
    
    # Azure Form Recognizer
    azure_form_recognizer_endpoint: Optional[str] = None
    azure_form_recognizer_key: Optional[str] = None
    
    # Database
    database_url: str
    
    # Application settings
    api_title: str = "AI Knowledge Hub"
    api_version: str = "1.0.0"
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
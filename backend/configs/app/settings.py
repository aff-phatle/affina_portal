"""
Application settings module
"""
import os
from typing import List


class AppSettings:
    """Application settings class"""
    
    def __init__(self):
        self.app_name = "Affina Portal CDC"
        self.version = "1.0.0"
        self.debug = os.getenv("DEBUG", "True") == "True"
        
        # CORS settings
        self.cors_origins: List[str] = [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
        
        # Upload settings
        self.upload_folder = "uploads"
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.allowed_extensions = [".xlsx", ".xls"]
        
        # Database table names
        self.staging_table = "stgContractObjectOffline"
        
        # Business logic settings
        self.duplicate_check_keys = ["contractId", "name", "majorName", "companyProviderName"]
        self.required_fields = ["contractId", "name", "majorName", "companyProviderName"]


# Global settings instance
app_settings = AppSettings()

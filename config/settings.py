"""
Configuration module for Foresight Corporate Strategy Co-pilot
Handles environment variables and API configurations
"""

import os
from dotenv import load_dotenv
from typing import Optional

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for managing API keys and settings"""
    
    # Google Gemini AI Configuration
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    GEMINI_MODEL: str = "gemini-2.5-flash"  # Using the latest Gemini 2.5 Flash model
    
    # Note: Google Search grounding is now built into Gemini 2.5 Flash
    # No separate search API configuration needed
    
    # Finnhub API Configuration
    FINNHUB_API_KEY: str = os.getenv("FINNHUB_API_KEY", "d2mv3gpr01qsk3oplqggd2mv3gpr01qsk3oplqh0")
    
    # ChromaDB Configuration
    CHROMA_DB_PATH: str = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    
    # Application Configuration
    IPC_PDF_PATH: str = "data/ipc.pdf"
    
    # Streamlit Configuration
    STREAMLIT_SERVER_PORT: int = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
    STREAMLIT_SERVER_ADDRESS: str = os.getenv("STREAMLIT_SERVER_ADDRESS", "localhost")
    
    @classmethod
    def validate_config(cls) -> dict:
        """Validate that all required configuration values are set"""
        missing_configs = []
        warnings = []
        
        if not cls.GOOGLE_API_KEY:
            missing_configs.append("GOOGLE_API_KEY")
        
        if not cls.FINNHUB_API_KEY:
            warnings.append("FINNHUB_API_KEY (Market Intelligence will be limited)")
        
        if not os.path.exists(cls.IPC_PDF_PATH):
            warnings.append(f"IPC PDF not found at {cls.IPC_PDF_PATH} (Legal Inquiry will be limited)")
        
        return {
            "missing_required": missing_configs,
            "warnings": warnings,
            "is_valid": len(missing_configs) == 0
        }
    
    @classmethod
    def get_config_status(cls) -> str:
        """Get a human-readable configuration status"""
        validation = cls.validate_config()
        
        if not validation["is_valid"]:
            return f"❌ Missing required configuration: {', '.join(validation['missing_required'])}"
        
        if validation["warnings"]:
            return f"⚠️ Configuration warnings: {', '.join(validation['warnings'])}"
        
        return "✅ All configurations are properly set"

# Create a global config instance
config = Config()

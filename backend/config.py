import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the backend application"""
    
    # Database configuration
    DB_MODE = os.getenv('DB_MODE', 'sqlite')  # 'sqlite' or 'supabase'
    
    # SQLite configuration
    SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'sehaty-shifa.db')
    
    # Supabase configuration
    SUPABASE_URL = os.getenv('VITE_SUPABASE_URL')
    SUPABASE_KEY = os.getenv('VITE_SUPABASE_ANON_KEY')
    
    # Security configuration
    JWT_SECRET = os.getenv('JWT_SECRET', 'your-fallback-secret-key-change-in-production')
    
    # API configuration
    API_HOST = '0.0.0.0'
    API_PORT = int(os.getenv('API_PORT', 5000))
    
    # CORS configuration
    if os.getenv('VITE_APP_ENV') == 'development':
        CORS_ORIGINS = ["http://localhost:8080"]
    else:
        # In production, specify your actual domain(s)
        CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:8080').split(',')
    
    @classmethod
    def get_database_url(cls):
        """Get the appropriate database URL based on DB_MODE"""
        if cls.DB_MODE == 'sqlite':
            return f"sqlite:///{cls.SQLITE_DB_PATH}"
        elif cls.DB_MODE == 'supabase' and cls.SUPABASE_URL:
            return cls.SUPABASE_URL
        else:
            # Fallback to SQLite if mode is not properly configured
            return f"sqlite:///{cls.SQLITE_DB_PATH}"

# Create a global config instance
config = Config()
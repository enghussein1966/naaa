import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Add the current directory to the path to import config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import config

# Get database URL from configuration
SQLALCHEMY_DATABASE_URL = config.get_database_url()

# Configure engine with appropriate connection args based on database mode
if config.DB_MODE == 'sqlite':
    connect_args = {"check_same_thread": False}
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args=connect_args)
else:
    engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()
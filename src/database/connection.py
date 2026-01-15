from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()

# Configuração do Banco de Dados (PostgreSQL)
# Exemplo: postgresql://user:password@localhost:5432/energia_db
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/energia_db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Dependency Injection para Sessão de Banco de Dados"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

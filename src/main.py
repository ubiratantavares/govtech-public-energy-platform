import sys
import os
from fastapi import FastAPI
from contextlib import asynccontextmanager

# Adiciona o diretório raiz ao PYTHONPATH para imports funcionarem
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.connection import engine, Base
# Importa modelos para garantir que sejam registrados no SQLAlchemy
from src.services.aneel_service import TarifaAneel 

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Cria as tabelas no banco de dados
    print("Inicializando banco de dados...")
    Base.metadata.create_all(bind=engine)
    print("Banco de dados configurado.")
    yield
    # Shutdown: (Opcional) Limpeza de recursos
    print("Desligando aplicação...")

app = FastAPI(
    title="Energia Pública Inteligente API",
    description="API para gestão inteligente de energia no setor público.",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/health", tags=["Healthcheck"])
async def health_check():
    """
    Endpoint para verificar se a API está online.
    """
    return {"status": "ok", "message": "Sistema Energia Pública Inteligente Online"}

from fastapi import UploadFile, File, HTTPException
import shutil
import uuid
from src.services.ocr_service import OCRService

@app.post("/upload", tags=["Ingestão"])
async def upload_fatura(file: UploadFile = File(...)):
    """
    Recebe um arquivo PDF, salva temporariamente e processa via OCR.
    """
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Apenas arquivos PDF são permitidos.")
    
    # Gera nome único para o arquivo
    file_id = str(uuid.uuid4())
    file_path = f"data/uploads/{file_id}.pdf"
    
    # Garante que o diretório existe
    os.makedirs("data/uploads", exist_ok=True)
    
    try:
        # Salva o arquivo
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Processa com OCR Service
        ocr_service = OCRService()
        fatura_dto = ocr_service.processar_pdf(file_path)
        
        return {
            "id": file_id,
            "filename": file.filename,
            "status": "processado",
            "dados": fatura_dto # FastAPI serializa o DTO automaticamente se for Pydantic ou dict
        }
        
    except Exception as e:
        # Em caso de erro, tenta limpar o arquivo
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=f"Erro ao processar arquivo: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    # Em produção, rodar via linha de comando: uvicorn src.main:app --host 0.0.0.0 --port 8000
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)

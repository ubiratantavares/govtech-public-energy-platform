from fastapi.testclient import TestClient
from src.main import app
import os
from unittest.mock import MagicMock, patch

client = TestClient(app)

def test_upload_pdf_success():
    # Mock do OCRService para não depender de arquivos reais ou LLM
    with patch("src.main.OCRService") as MockOCR:
        mock_instance = MockOCR.return_value
        mock_instance.processar_pdf.return_value = {"valor_total": 100.0, "consumo": 500}
        
        # Cria um PDF fake em memória
        file_content = b"%PDF-1.4 mock content"
        
        response = client.post(
            "/upload",
            files={"file": ("test.pdf", file_content, "application/pdf")}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["filename"] == "test.pdf"
        assert data["status"] == "processado"
        assert data["dados"] == {"valor_total": 100.0, "consumo": 500}
        
        # Verifica se o arquivo foi salvo (mocked, mas a lógica de salvar roda antes do mock do OCR)
        # Como estamos mockando a classe instanciada dentro da rota, o open() ainda acontece.
        # Para um teste unitário puro, deveríamos mockar o open/shutil também, mas aqui é integração leve.

def test_upload_invalid_file_type():
    response = client.post(
        "/upload",
        files={"file": ("test.txt", b"text content", "text/plain")}
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Apenas arquivos PDF são permitidos."

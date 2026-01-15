import queue
import threading
import time
import logging
from typing import List
from src.services.ocr_service import OCRService
from src.dto.fatura import Fatura

logger = logging.getLogger(__name__)

class RetryQueueService:
    """
    Serviço de fila de reprocessamento para faturas que falharam na extração via Agente.
    Executa em background para não bloquear o fluxo principal.
    """
    
    def __init__(self):
        self.queue = queue.Queue()
        self.ocr_service = OCRService()
        self.running = False
        self.worker_thread = None

    def add_to_retry(self, file_path: str):
        """Adiciona um arquivo à fila de reprocessamento."""
        logger.info(f"Adicionando {file_path} à fila de retry.")
        self.queue.put(file_path)

    def start_worker(self):
        """Inicia o worker em background."""
        if not self.running:
            self.running = True
            self.worker_thread = threading.Thread(target=self._process_queue, daemon=True)
            self.worker_thread.start()
            logger.info("Worker de retry iniciado.")

    def stop_worker(self):
        """Para o worker."""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join()

    def _process_queue(self):
        """Loop de processamento da fila."""
        while self.running:
            try:
                # Espera por um item na fila com timeout para permitir verificar self.running
                file_path = self.queue.get(timeout=1)
                
                logger.info(f"Reprocessando {file_path}...")
                
                # Tenta processar novamente, forçando o uso do agente se possível
                # Aqui poderíamos ter uma lógica específica de 'force_agent=True' no OCRService
                # Por enquanto, chamamos o método padrão, esperando que a transitoriedade tenha passado
                try:
                    # Pequeno delay para evitar martelar a API se for rate limit
                    time.sleep(2) 
                    fatura = self.ocr_service.processar_pdf(file_path)
                    
                    # Se chegou aqui, sucesso (ou fallback funcionou de novo)
                    # Idealmente, verificaríamos se 'usou_agente' foi True, mas o OCRService encapsula isso.
                    # Para um sistema real, o OCRService deveria retornar metadados sobre o método usado.
                    
                    logger.info(f"Reprocessamento de {file_path} concluído.")
                    
                    # TODO: Persistir o resultado atualizado no banco de dados
                    # Isso exigiria injetar o repositório ou callback aqui.
                    
                except Exception as e:
                    logger.error(f"Falha no reprocessamento de {file_path}: {e}")
                
                self.queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Erro no worker de retry: {e}")

# Instância global (Singleton simplificado)
retry_service = RetryQueueService()

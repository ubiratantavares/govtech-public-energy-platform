# Documentação da Sprint 2: Ingestão de Dados e OCR

## Projeto: Energia Pública Inteligente

**Período:** Semanas 3-4
**Objetivo da Sprint:** Implementar a capacidade de receber arquivos de faturas (PDF) via API e extrair dados brutos utilizando o serviço de OCR existente.

## 📋 Resumo das Histórias de Usuário (User Stories)

| ID | Título | Estimativa | Prioridade |
| :--- | :--- | :--- | :--- |
| **US-05** | Endpoint de Upload de Arquivos | 3 pts | Alta |
| **US-06** | Serviço de Armazenamento Local | 2 pts | Média |
| **US-07** | Integração do Serviço de OCR | 5 pts | Alta |
| **US-08** | Testes de Integração (Upload + OCR) | 3 pts | Alta |

## 📝 Detalhamento das Atividades

### US-05: Endpoint de Upload de Arquivos

**Como** sistema cliente (Frontend), **quero** enviar um arquivo PDF para a API, **para que** ele seja processado.

* **Atividades:**
  * [ ] Criar endpoint `POST /upload` em `src/main.py` (ou router dedicado).
  * [ ] Utilizar `UploadFile` do FastAPI para receber o binário.
  * [ ] Validar tipo de arquivo (apenas PDF e imagens permitidos).
  * [ ] Retornar ID do arquivo ou status de sucesso.

* **Critérios de Aceite:**
  * Upload de PDF retorna 200 OK.
  * Upload de .exe ou .txt retorna 400 Bad Request.

### US-06: Serviço de Armazenamento Local

**Como** API, **quero** salvar o arquivo recebido temporariamente, **para que** o OCR possa lê-lo do disco.

* **Atividades:**
  * [ ] Criar diretório `data/uploads` (se não existir).
  * [ ] Implementar lógica para salvar `UploadFile` no disco com nome único (UUID).
  * [ ] Garantir limpeza de arquivos temporários após processamento (opcional para esta sprint).

* **Critérios de Aceite:**
  * Arquivo enviado aparece na pasta `data/uploads`.

### US-07: Integração do Serviço de OCR

**Como** API, **quero** chamar o `ocr_service.py` existente, **para que** eu obtenha o texto extraído do PDF.

* **Atividades:**
  * [ ] Importar `src.services.ocr_service`.
  * [ ] No endpoint `/upload`, após salvar, chamar a função de extração do serviço.
  * [ ] Retornar o texto extraído no corpo da resposta (JSON).

* **Critérios de Aceite:**
  * Resposta do endpoint contém chaves como `text` ou `data` com o conteúdo do PDF.
  * Serviço de OCR não quebra com PDFs válidos.

### US-08: Testes de Integração

**Como** QA, **quero** garantir que o fluxo Upload -> Salvar -> OCR funcione, **para que** não haja regressão.

* **Atividades:**
  * [ ] Criar `tests/test_upload.py`.
  * [ ] Criar mock de arquivo PDF para teste.
  * [ ] Testar fluxo completo de sucesso.

* **Critérios de Aceite:**
  * Testes passando no CI.

## 🛠️ Definição de Pronto (DoD)

1. Endpoint `/upload` funcional e documentado no Swagger.
2. Serviço de OCR integrado e retornando texto.
3. Testes de integração passando.

# GovTech Public Energy Platform

**GovTech Public Energy Platform** é uma plataforma open-source orientada à política pública baseada em dados, dedicada à gestão inteligente do consumo, custo e governança da energia elétrica no setor público municipal.

## 🚀 Como Rodar (Docker)

### Pré-requisitos

* Docker
* Docker Compose

### Passos

1. Clone o repositório:

    ```bash
    git clone https://github.com/ubiratantavares/govtech-public-energy-platform.git
    cd govtech-public-energy-platform
    ```

2. Suba o ambiente com Docker Compose:

    ```bash
    docker-compose up --build
    ```

3. Acesse a aplicação:
    * **API (Docs):** [http://localhost:8000/docs](http://localhost:8000/docs)
    * **Dashboard:** [http://localhost:8501](http://localhost:8501)

## 🛠️ Desenvolvimento Local

Para rodar localmente sem Docker:

1. Crie um ambiente virtual:

    ```bash
    python -m venv venv
    source venv/bin/activate  # Linux/Mac
    # venv\Scripts\activate  # Windows
    ```

2. Instale as dependências:

    ```bash
    pip install -r src/requirements.txt
    ```

3. Rode a API:

    ```bash
    uvicorn src.main:app --reload
    ```

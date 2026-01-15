# Documentação da Sprint 1: Fundação e Setup

## Projeto: Energia Pública Inteligente

**Período:** Semanas 1-2
**Objetivo da Sprint:** Estabelecer o ambiente de desenvolvimento, configurar a infraestrutura DevOps básica e colocar no ar a estrutura inicial da API (Backend).

---

## 📋 Resumo das Histórias de Usuário (User Stories)

| ID | Título | Estimativa | Prioridade |
| :--- | :--- | :--- | :--- |
| **US-01** | Configuração do Repositório e Versionamento | 2 pts | Alta |
| **US-02** | Containerização do Ambiente (Docker) | 3 pts | Alta |
| **US-03** | Estrutura Inicial do Backend (FastAPI) | 5 pts | Alta |
| **US-04** | Pipeline de CI (Integração Contínua) | 3 pts | Média |

---

## 📝 Detalhamento das Atividades

### US-01: Configuração do Repositório e Versionamento

**Como** desenvolvedor, **quero** um repositório Git configurado com padrões de projeto, **para que** o código seja versionado e organizado desde o início.

* **Atividades:**
  * [ ] Verificar configuração do Git e Remote (`git remote -v`).
  * [ ] Criar arquivo `.gitignore` específico para Python, OS (Mac/Linux/Windows) e IDEs (VSCode).
  * [ ] Criar `README.md` com título, descrição do projeto e instruções de "Como Rodar".
  * [ ] Definir estrutura de pastas padrão (ex: `src/`, `docs/`, `tests/`, `infra/`).

* **Critérios de Aceite:**
  * Repositório criado e acessível.
  * Arquivos temporários (`__pycache__`, `.env`) ignorados corretamente.
  * Estrutura de pastas segue o padrão Clean Architecture definido.

### US-02: Containerização do Ambiente (Docker)

**Como** desenvolvedor, **quero** rodar a aplicação em containers Docker, **para que** o ambiente seja consistente entre desenvolvimento e produção.

* **Atividades:**
  * [ ] Criar `Dockerfile` para a aplicação Python (usar imagem base leve, ex: `python:3.10-slim`).
  * [ ] Criar `docker-compose.yml` declarando o serviço da API.
  * [ ] Configurar `devcontainer.json` para integração com VS Code (opcional, mas recomendado).

* **Critérios de Aceite:**
  * Comando `docker-compose up` sobe o container sem erros.
  * Aplicação acessível via `localhost`.

### US-03: Estrutura Inicial do Backend (FastAPI)

**Como** desenvolvedor, **quero** uma API FastAPI estruturada, **para que** eu possa começar a criar endpoints de negócio nas próximas sprints.

* **Atividades:**
  * [ ] Validar dependências em `requirements.txt`.
  * [ ] Refatorar `src/main.py` para garantir padrões Clean Architecture (se necessário).
  * [ ] Verificar endpoint de Healthcheck existente ou criar se ausente.
  * [ ] Validar estrutura de pastas (`models`, `services`, `views`) contra o padrão definido.

* **Critérios de Aceite:**
  * Endpoint `/health` responde status 200.
  * Documentação automática (Swagger UI) acessível em `/docs`.

### US-04: Pipeline de CI (Integração Contínua)

**Como** DevOps, **quero** um pipeline que verifique a qualidade do código automaticamente, **para que** código quebrado ou fora do padrão não entre na branch principal.

* **Atividades:**
  * [ ] Configurar Linter e Formatter (`ruff` ou `blue`).
  * [ ] Configurar framework de testes (`pytest`).
  * [ ] Criar teste unitário simples para o endpoint `/health`.
  * [ ] Criar arquivo de workflow (ex: `.github/workflows/ci.yml`) para rodar lint e testes a cada Push.

* **Critérios de Aceite:**
  * Pipeline roda com sucesso no GitHub/GitLab.
  * Push com erro de sintaxe ou teste falhando quebra o build.

---

## 🛠️ Definição de Pronto (Definition of Done - DoD)

Para esta sprint ser considerada concluída:

1. Todo o código deve estar commitado na branch `main` (ou `develop`).
2. O container Docker deve subir a aplicação com um único comando.
3. O endpoint `/health` deve estar funcional.
4. O pipeline de CI deve estar verde (passando).

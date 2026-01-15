# Checklist de Atividades - Roadmap Ágil (12 Meses)

## Projeto: Energia Pública Inteligente

**Versão:** 1.0
**Metodologia:** Scrum (Sprints Quinzenais)

---

## 📅 Trimestre 1 (Q1): Fundação e MVP 1

**Foco:** Infraestrutura, Ingestão de Dados e Auditoria Básica.

### Sprints 1-3: Setup e Ingestão (Semanas 1-6)

#### DevOps & Infraestrutura

- [ ] Validar repositório Git existente e estratégia de branching (Git Flow).
- [ ] Configurar Docker Compose (App, DB, OCR Service).
- [ ] Configurar Pipeline CI básico (Linting: Ruff, Testes: Pytest).
- [ ] Configurar ambiente de desenvolvimento local (DevContainer).

#### Backend (FastAPI)

- [ ] Validar estrutura existente do projeto FastAPI (`src/main.py`, `src/services`).
- [ ] Refatorar endpoint `POST /upload` se necessário para adequação aos novos requisitos.
- [ ] Validar serviço de armazenamento de arquivos existente.
- [ ] Verificar integração do Tesseract OCR em `src/services`.

#### Dados

- [ ] Definir esquema inicial do Banco de Dados (SQLAlchemy models).
- [ ] Criar migrações iniciais (Alembic).

### Sprints 4-6: Auditoria Básica e Frontend (Semanas 7-12)

#### Backend

- [ ] Implementar parser de texto para extrair: Data, Valor Total, Consumo kWh.
- [ ] Criar regra de validação: `Valor Total > 0`.
- [ ] Criar regra de validação: `Data de Vencimento` válida.
- [ ] Expor endpoint `GET /faturas` para listagem.

#### Frontend (Streamlit)

- [ ] Criar tela de Upload de Arquivos.
- [ ] Criar tabela de listagem de faturas processadas.
- [ ] Exibir detalhes da extração (JSON viewer) para conferência.

#### QA

- [ ] Testes unitários para o Parser de PDF.
- [ ] Testes de integração para o endpoint de Upload.

---

## 📅 Trimestre 2 (Q2): Inteligência e RAG (REN 1.000)

**Foco:** Conformidade Regulatória com IA e LangChain.

### Sprints 7-9: RAG e Base Vetorial (Semanas 13-18)

#### Dados & IA

- [ ] Configurar ChromaDB (Vector Store) via Docker.
- [ ] Processar PDF da REN 1.000/2021 (Chunking e Embedding).
- [ ] Implementar pipeline de ingestão de documentos regulatórios.
- [ ] Criar função de busca semântica (`retrieve_context`).

#### Backend

- [ ] Integrar OpenAI API ou LLM Local (Ollama) via LangChain.
- [ ] Criar endpoint `POST /analise-regulatoria` que recebe uma dúvida e usa RAG.

### Sprints 10-12: Agentes e Auditoria Avançada (Semanas 19-24)

#### IA (LangChain)

- [ ] Implementar Agente "Auditor de Tarifas".
- [ ] Criar Prompt Template para validação de Bandeiras Tarifárias.
- [ ] Implementar Tool para consulta de tarifas vigentes (Mock ou API ANEEL).

#### DevOps

- [ ] Configurar Pipeline CD (Deploy automático em Staging).
- [ ] Configurar variáveis de ambiente seguras (Secrets Management).

#### Frontend

- [ ] Adicionar aba "Auditoria IA" no dashboard.
- [ ] Exibir justificativa da IA para cada alerta gerado.

---

## 📅 Trimestre 3 (Q3): Engenharia de Contexto (Acontext)

**Foco:** Memória de Longo Prazo e Analytics.

### Sprints 13-15: Acontext e Aprendizado (Semanas 25-30)

#### IA & Engenharia de Contexto

- [ ] Integrar biblioteca/serviço Acontext.
- [ ] Implementar ciclo "Armazenar": Salvar logs de interação do usuário.
- [ ] Implementar ciclo "Observar": Detectar correções manuais do usuário no frontend.
- [ ] Implementar ciclo "Aprender": Gerar SOPs automáticos (ex: "Sempre classificar UC X como Hospital").

#### Backend

- [ ] Criar endpoint de Feedback (`POST /feedback`).
- [ ] Atualizar Agente Auditor para consultar memória de longo prazo (Acontext) antes de responder.

### Sprints 16-18: Analytics e MT&R (Semanas 31-36)

#### Dados & Analytics

- [ ] Treinar modelo Scikit-learn para prever consumo esperado (Baseline).
- [ ] Implementar cálculo de KPIs MT&R (kWh/m², R$/aluno).
- [ ] Criar Job diário para recalcular indicadores.

#### Frontend

- [ ] Criar Dashboard Gerencial (Gráficos de Linha/Barra).
- [ ] Implementar filtros por Unidade, Período e Tipo de Despesa.

---

## 📅 Trimestre 4 (Q4): Produção, Escala e Governança

**Foco:** Segurança, Performance e Rollout.

### Sprints 19-21: Hardening e Segurança (Semanas 37-42)

#### QA & Segurança

- [ ] Executar testes de carga (Locust) no endpoint de OCR.
- [ ] Realizar Scan de Vulnerabilidades (Snyk/SonarQube).
- [ ] Implementar Rate Limiting na API.

#### DevOps

- [ ] Configurar Monitoramento (Prometheus + Grafana).
- [ ] Criar Dashboards de infraestrutura (CPU, RAM, Latência).
- [ ] Configurar Alertas (Email/Slack) para erros 5xx.

### Sprints 22-24: Rollout e Documentação (Semanas 43-48)

#### Documentação

- [ ] Escrever Manual do Usuário (com screenshots).
- [ ] Documentar API (Swagger/Redoc atualizado).
- [ ] Criar guia de Disaster Recovery.

#### Operações

- [ ] Provisionar ambiente de Produção.
- [ ] Realizar migração de dados final.
- [ ] Treinamento com usuários piloto.
- [ ] Go-Live! 🚀

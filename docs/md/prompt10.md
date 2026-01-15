# Pergunta

Como configurar ferramentas paralelas em um agente ReAct no LangChain?

# Resposta

É possível configurar uso paralelo de ferramentas em um agente ReAct no ecossistema LangChain, mas hoje isso costuma ser feito combinando o agente com mecanismos de paralelismo (assíncrono ou LangGraph), não apenas com um único helper simples.[1][2]

## 1. Entendendo o que é “paralelo” no contexto ReAct

- Modelos atuais podem devolver **vários tool_calls em uma única resposta**, o que permite executar essas tools de forma concorrente entre duas iterações de LLM, reduzindo latência.[2][3]
- O `AgentExecutor` pode ser adaptado para, ao receber mais de uma ação de ferramenta, dispará‑las com `asyncio.gather` (Python) ou mecanismo equivalente, em vez de rodar cada uma sequencialmente.[4][2]

## 2. Configuração básica com Agent + AgentExecutor

Em alto nível, a configuração segue três passos (omitindo detalhes de código):

- Criar o agente ReAct (por exemplo, com `create_react_agent`/`createReactAgent`), passando LLM e lista de tools (OCR, consulta fiscal, banco de dados etc.).[5][6][1]
- Usar um `AgentExecutor` customizado (ou lógica equivalente) que, quando o LLM retornar **múltiplas ações**, execute as chamadas de tools em paralelo com `asyncio.gather` (ou thread pool) antes de voltar ao LLM com todas as observações de uma vez.[2][4]
- Garantir que as tools tenham versões assíncronas (`arun`/`ainvoke`) ou sejam envolvidas em executores de thread para realmente tirar proveito do paralelismo.[4][2]

## 3. Uso de LangGraph para paralelismo mais estruturado

- A documentação de LangGraph mostra que é possível modelar **nós de ferramenta em paralelo**, colocando múltiplos nós no mesmo “super‑step” do grafo, o que permite que várias ações externas rodem simultaneamente dentro de um fluxo de agente ReAct.[7][8]
- Isso é útil quando o próprio fluxo prevê, por exemplo, “buscar dados fiscais” e “consultar ERP” em ramos separados que se juntam depois, mantendo o padrão ReAct no nó de agente que decide quando disparar esses ramos.[8][9]

## 4. Limitações e cuidados práticos

- Há issues abertas indicando que certas implementações de `createReactAgent` em streaming ainda têm problemas com tool calls paralelos, exigindo ajustes ou desativação de paralelismo em alguns casos.[10][11]
- É importante testar bem: paralelismo pode complicar logs, replays e controle de erros, então vale começar com poucas tools em paralelo e observar o comportamento no LangSmith ou ferramenta de tracing equivalente.[12][2]

Se quiser, na próxima mensagem pode ser montado um esqueleto de código em Python com `asyncio.gather` para executar duas consultas fiscais em paralelo dentro de um agente ReAct.

[1](https://docs.langchain.com/oss/python/langchain/agents)
[2](https://github.com/langchain-ai/langchain/discussions/21869)
[3](https://blog.langchain.com/parallel-function-calling-extraction/)
[4](https://www.youtube.com/watch?v=CNpDM3IiqKo)
[5](https://api.python.langchain.com/en/latest/agents/langchain.agents.react.agent.create_react_agent.html)
[6](https://v03.api.js.langchain.com/functions/langchain.agents.createReactAgent.html)
[7](https://docs.langchain.com/oss/python/langgraph/graph-api)
[8](https://docs.langchain.com/oss/python/langgraph/workflows-agents)
[9](https://www.langchain.com/langgraph)
[10](https://forum.langchain.com/t/parallel-tool-calling-in-langgraph/439)
[11](https://github.com/langchain-ai/langgraphjs/issues/1289)
[12](https://dev.to/muskanfatim/do-agents-call-tools-every-time-heres-the-truth-and-how-to-control-it-6o6)
[13](https://www.reddit.com/r/LangChain/comments/1dmtcyn/looking_for_ideas_how_to_handle_parallel_tool/)
[14](https://github.com/langchain-ai/langchain/issues/34010)
[15](https://github.com/langchain-ai/langchain/discussions/27755)
[16](https://www.reddit.com/r/LangChain/comments/1mzuytq/1_tool_called_multiple_times_vs_calling_multiple/)
[17](https://www.youtube.com/watch?v=l7lvoiCvcVU)
[18](https://github.com/pydantic/pydantic-ai/issues/1096)
[19](https://stackoverflow.com/questions/79332599/using-langgraph-instruct-anthropic-to-disable-parallel-tool-use)
[20](https://community.n8n.io/t/agent-calling-multiple-instances-of-tool-n8n-workflow-for-different-queries-yet-passes-only-one-query-to-all-instances/97928)
[21](https://www.linkedin.com/posts/giuseppemurro_parallel-nodes-in-langgraph-managing-concurrent-activity-7384913596180336640-OFJX)
[22](https://stackoverflow.com/questions/79738038/model-returns-mutiple-tools-to-call-even-when-parallel-tool-calls-is-set-to-f)


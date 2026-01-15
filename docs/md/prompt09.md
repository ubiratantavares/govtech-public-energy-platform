# Pergunta

"Quais recursos do Langchain facilitam a implementação de agentes ReAct com múltiplas ações externas"

# Resposta

"Alguns recursos do LangChain foram feitos exatamente para facilitar agentes ReAct que usam várias ações externas (várias “tools”) de forma dinâmica.[1][2]

## Sistema de tools

- O módulo de **Tools** permite registrar funções como ações externas (OCR, consulta a banco, APIs fiscais etc.), com nome, descrição e esquema de entrada, para que o modelo escolha qual chamar a cada passo.[3][1]
- O agente pode invocar **várias tools em sequência**, decidir não usar nenhuma ou repetir chamadas até ter informações suficientes para responder, tudo dentro do loop ReAct.[4][1]

## Agentes ReAct e criação de agentes

- Funções como `createReactAgent`/`create_react_agent` recebem um LLM, um conjunto de tools e um prompt ReAct, devolvendo um “runnable” que implementa o ciclo Thought → Action → Observation.[2][5]
- Esse agente é executado via `AgentExecutor`, que coordena as chamadas de ferramenta, o estado intermediário e a resposta final, sem que seja preciso codificar manualmente a orquestração passo a passo.[6][1]

## Suporte a múltiplas ações e workflows

- A documentação destaca que os agentes conseguem **encadear múltiplas tool calls**, selecionar ferramentas dinamicamente com base nos resultados anteriores e aplicar lógica de retry/erro para cada ação.[7][1]
- Extensões como LangGraph permitem construir gráficos de execução com nós de agente e nós de ferramenta, o que facilita cenários com muitas tools e fluxos complexos (por exemplo, extração, validação, auditoria, relatório).[8][9]

Em conjunto, esses recursos permitem que um agente ReAct em LangChain use várias ações externas de forma autônoma, adaptando a sequência de ferramentas às necessidades de cada tarefa.

[1](https://docs.langchain.com/oss/python/langchain/agents)
[2](https://v03.api.js.langchain.com/functions/langchain.agents.createReactAgent.html)
[3](https://docs.langchain.com/oss/javascript/langchain/tools)
[4](https://github.com/botextractai/ai-langchain-react-agent)
[5](https://api.python.langchain.com/en/latest/agents/langchain.agents.react.agent.create_react_agent.html)
[6](https://github.com/langchain-ai/langchain/discussions/23832)
[7](https://github.com/langchain-ai/langchain/discussions/27755)
[8](https://langchain-ai.github.io/langgraph/how-tos/react-agent-from-scratch/)
[9](https://langchain-ai.github.io/langgraph/how-tos/many-tools/)
[10](https://www.langchain.com/langchain)
[11](https://www.reddit.com/r/LangChain/comments/14z25m2/have_you_had_good_results_passing_an_agent/)
[12](https://www.ibm.com/think/tutorials/using-langchain-tools-to-build-an-ai-agent)
[13](https://airbyte.com/data-engineering-resources/using-langchain-react-agents)
[14](https://www.restack.io/docs/langchain-react-agent-knowledge-cat-ai)
[15](https://blog.langchain.com/tool-calling-with-langchain/)
[16](https://www.kaggle.com/code/ksmooi/langchain-tool-integrated-with-react-agent)
[17](https://www.digitalapplied.com/blog/langchain-ai-agents-guide-2025)
[18](https://www.youtube.com/watch?v=gCA4auiJ_ng)
[19](https://docs.cloud.google.com/agent-builder/agent-engine/develop/langchain?hl=pt-br)
[20](https://docs.langchain.com/oss/python/langgraph/workflows-agents)"


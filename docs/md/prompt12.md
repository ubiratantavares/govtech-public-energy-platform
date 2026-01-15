# Pergunta

Como persistir o estado entre chamadas de ferramentas em ReAct

# Resposta

Para persistir estado entre chamadas de ferramentas em um agente ReAct com LangChain, o caminho é usar o mecanismo de memória/estado do agente em vez de tentar “passar variáveis na mão” a cada tool.[1][2]

## Usando memória em agentes (LangChain “clássico”)

- Agentes podem receber um objeto de **memory** (por exemplo, `ConversationBufferMemory`, `ConversationSummaryMemory` ou um memory customizado) que armazena histórico de mensagens e variáveis entre passos do loop ReAct.[2][3]
- A cada iteração Thought → Action → Observation, o agent executor atualiza essa memória; nas próximas chamadas ao LLM, o conteúdo da memória é injetado no prompt (por exemplo, via variável `history`), permitindo que o agente “lembre” resultados de ferramentas anteriores.[4][3]

## Estado estruturado com LangGraph

- Em LangGraph, o estado do agente é um objeto compartilhado (`AgentState`) que flui pelo grafo e guarda mensagens, resultados intermediários, flags, etc.[5][6]
- Ferramentas podem **escrever diretamente no estado**: a documentação de short‑term memory descreve que tools podem retornar atualizações de estado, que são mescladas ao estado global após cada execução, ficando disponíveis para os próximos passos do ReAct.[7][6]

## Persistência entre execuções (threads/checkpointer)

- Para não perder o estado quando a execução termina ou para retomar depois, LangGraph usa um **checkpointer** (por exemplo, `MemorySaver`, banco de dados ou LangSmith) e um identificador de thread, o que permite recuperar o estado completo e continuar o loop de agente mais tarde.[8][2][5]
- Assim, o agente pode manter contexto não só entre tool calls dentro de uma mesma execução, mas também entre sessões de uso (útil para processos fiscais de longa duração).[9][2]

## Guardando resultados de ferramentas

- Em termos práticos, sempre que uma tool calcular algo importante (ex.: totais de impostos, CFOPs validados, status de auditoria), ela deve devolver esses dados num formato que o agente armazene no estado/memória e referencie nos próximos Thoughts em vez de recalcular ou chamar a mesma ferramenta de novo.[10][7]
- O próprio LangChain permite acessar esses “intermediate_steps” (ações + observações) e usá‑los tanto para logging quanto para alimentar prompts ou atualizar estruturas de estado adicionais.[11][12]

Com isso, o agente ReAct passa a ter uma memória curta estruturada, podendo encadear várias ações externas com contexto acumulado e retomável.

[1](https://docs.langchain.com/oss/python/langchain/agents)
[2](https://docs.langchain.com/oss/python/concepts/memory)
[3](https://milvus.io/ai-quick-reference/how-do-i-manage-state-between-chain-steps-in-langchain)
[4](https://docs.langchain.com/oss/javascript/langchain/agents)
[5](https://www.linkedin.com/pulse/exploring-langgraph-powerful-library-state-management-ai-workflows-v4vtf)
[6](https://www.datacamp.com/tutorial/langgraph-agents)
[7](https://docs.langchain.com/oss/python/langchain/short-term-memory)
[8](https://docs.langchain.com/oss/javascript/langgraph/persistence)
[9](https://www.ibm.com/think/tutorials/build-agentic-workflows-langgraph-granite)
[10](https://docs.langchain.com/oss/python/langchain/context-engineering)
[11](https://github.com/langchain-ai/langchain/issues/8579)
[12](https://forum.langchain.com/t/create-react-agent-and-intermediate-steps-without-an-agentexecutor/518)
[13](https://github.com/langchain-ai/langgraphjs/issues/1223)
[14](https://stackoverflow.com/questions/78699723/how-to-access-intermediate-steps-of-langchain-agent-react-in-real-time-while-wai)
[15](https://forum.langchain.com/t/langchain-create-react-agent-tool-callings-always-use-the-same-input/1829)
[16](https://www.getzep.com/ai-agents/langgraph-tutorial/)
[17](https://www.metriccoders.com/post/langgraph-building-stateful-multi-agent-workflows-with-langchain)
[18](https://www.youtube.com/watch?v=8XYkfSDpbEo)
[19](https://dev.to/jamesli/langgraph-state-machines-managing-complex-agent-task-flows-in-production-36f4)
[20](https://github.com/langchain-ai/langchainjs/discussions/3529)

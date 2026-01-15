# Pergunta

Exemplos de prompt para decidir qual ferramenta chamar primeiro

# Resposta

Sim, dá para orientar bem um agente ReAct no LangChain a decidir qual ferramenta chamar primeiro usando um bom prompt de sistema/instruções.[1][2]

## Estrutura básica do prompt

Use sempre a ideia “pense antes de agir” e liste as tools com descrição clara. Algo como:[3][4]

> Você é um agente que segue o padrão ReAct (Thought → Action → Observation).  
> Primeiro, pense passo a passo sobre qual informação falta.  
> Depois, escolha **apenas a ferramenta mais adequada para o próximo passo**, com base no nome e na descrição de cada ferramenta.  
> Só chame outra ferramenta após analisar a observação da anterior.

## Exemplo genérico de prompt com foco em escolha da primeira tool

> Ferramentas disponíveis:  
> - `buscar_nota_xml`: Use para ler e interpretar XML de NFe/NFCe/CTe/MDF-e.  
> - `ocr_pdf`: Use para extrair texto de PDFs escaneados.  
> - `consultar_regras_fiscais`: Use para recuperar regras e alíquotas fiscais atuais.  
> - `validar_impostos`: Use quando já tiver todos os dados da nota e quiser conferir cálculos de impostos.  
>   
> Dado o objetivo do usuário, siga estes passos:  
> 1. **Thought**: explique em 1–3 frases qual é o próximo passo lógico e que tipo de dado você precisa.  
> 2. **Action**: escolha **apenas UMA** ferramenta que melhor ajuda nesse próximo passo.  
> 3. **Action Input**: passe somente os parâmetros necessários.  
> 4. Aguarde a **Observation** e pense novamente antes de chamar outra ferramenta.

Esse tipo de instrução explicita que a decisão é local (“próximo passo”), não global, o que ajuda o modelo a escolher bem a primeira chamada.[5][6]

## Ajuste fino com exemplos (few‑shot)

Inclua 1–2 mini trajetórias de exemplo no prompt, no formato ReAct.[4][3]

> Pergunta: “Validar impostos de uma NFe em XML.”  
> Thought: “Antes de validar impostos, preciso ler o XML e extrair todos os campos fiscais.”  
> Action: `buscar_nota_xml`  
> Action Input: `{ "caminho_arquivo": "..." }`

> Pergunta: “Tenho só um PDF escaneado da fatura de energia.”  
> Thought: “Preciso primeiro extrair o texto do PDF escaneado.”  
> Action: `ocr_pdf`  
> Action Input: `{ "arquivo": "..." }`

Esses exemplos mostram explicitamente ao modelo o critério de escolha da primeira ferramenta, o que costuma melhorar bastante a seleção em agentes multi‑tool.[7][6]

[1](https://blog.scottlogic.com/2023/11/14/convincing-langchain.html)
[2](https://docs.langchain.com/oss/javascript/langchain/agents)
[3](https://www.promptingguide.ai/techniques/react)
[4](https://deepwiki.com/dair-ai/Prompt-Engineering-Guide/3.4-react-prompting)
[5](https://www.joinaischool.com/guides/prompt-engineering/react-prompting)
[6](https://www.reddit.com/r/LangChain/comments/1as71vq/challenges_in_tool_selection_for_multitool_agents/)
[7](https://www.width.ai/post/react-prompting)
[8](https://arize.com/docs/phoenix/cookbook/prompt-engineering/react-prompting)
[9](https://www.youtube.com/watch?v=PB7hrp0mz54)
[10](https://docs.latitude.so/examples/techniques/re-act-prompting)
[11](https://discuss.huggingface.co/t/effective-prompting-react-graphs/108302)
[12](https://www.reddit.com/r/LangChain/comments/1ddr9hj/how_does_this_langchain_agent_correctly_identify/)
[13](https://www.ibm.com/think/topics/react-agent)
[14](https://www.linkedin.com/pulse/ai-prompt-engineering-react-framework-rany-elhousieny-phd%E1%B4%AC%E1%B4%AE%E1%B4%B0-ofhlc)
[15](https://www.fabrixai.com/blog/react-prompting-revolutionizing-ai-interactions)
[16](https://www.promptingguide.ai/techniques/react.en)
[17](https://arxiv.org/html/2412.01262v2)
[18](https://docs.langchain.com/langsmith/use-tools)
[19](https://www.youtube.com/watch?v=5iS0Js-BSzQ)
[20](https://www.mercity.ai/blog-post/react-prompting-and-react-based-agentic-systems)


# Pergunta

Existe alguma API pública para acesso aos dados de Base de Dados das Tarifas das Distribuidoras de Energia Elétrica Relatório contendo os dados das Tarifas de Uso do Sistema de Distribuição. link: <https://portalrelatorios.aneel.gov.br/luznatarifa/basestarifas>

# Resposta

Boa pergunta — sim: a ANEEL disponibiliza os dados da “Base de Dados das Tarifas das Distribuidoras de Energia Elétrica” de forma pública, por meio de seu portal de dados abertos. ([Dados Abertos ANEEL][1])

### ✅ Onde está a API / Dados públicos

* O conjunto chamado **“Tarifas de aplicação das distribuidoras de energia elétrica”** está no portal de dados abertos da ANEEL. ([Dados Abertos ANEEL][1])
* Os dados podem ser obtidos em formatos como CSV, XML e JSON. ([Dados Abertos ANEEL][2])
* Isso significa que, para propósitos de automação ou integração, você pode tratá-lo como uma “API pública” (ou seja: dados acessíveis por HTTP e passíveis de consumo programático). ([Dados Abertos ANEEL][3])

### 📄 O que o dataset contém

* Valores de “Tarifa de Energia – TE” e “Tarifa de Uso do Sistema de Distribuição – TUSD” homologadas para distribuidoras. ([Dados Abertos ANEEL][2])
* Informações históricas desde 2010, com datas de vigência das homologações, base econômica, nome da distribuidora, etc. ([Dados Abertos ANEEL][1])

### ⚠️ Limitações / O que confirmar

* O dataset da ANEEL aparentemente corresponde às tarifas “de aplicação” homologadas, e não necessariamente a tarifas por unidade consumidora ou fatura individual, ou dados financeiros detalhados além de TE/TUSD.
* Talvez não contenha **todas** as variáveis disponíveis no relatório web completo (por exemplo, detalhamento de componentes tarifárias, subsídios, bandeiras, custos adicionais) — depende do que a ANEEL decidiu expor no CSV/XML/JSON.

Se quiser — posso verificar **diretamente** se existe uma **API REST pública com endpoints documentados** (não apenas CSV/XML) para esse dataset — o que facilitaria consumo automático. Quer que faça essa busca agora?

[1]: https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica?utm_source=chatgpt.com "Tarifas de aplicação das distribuidoras de energia elétrica - Conjunto de dados - Dados Abertos - Agência Nacional de Energia Elétrica"
[2]: https://dadosabertos.aneel.gov.br/dataset/5a583f3e-1646-4f67-bf0f-69db4203e89e/resource/2d3478e0-8aa0-4cd4-81a7-5f8967cd8804/download/dd-tarifas-por-distribuidora.pdf?utm_source=chatgpt.com "Dicionário Versão: 1.0"
[3]: https://dadosabertos.aneel.gov.br/?utm_source=chatgpt.com "Bem vindo - Dados Abertos - Agência Nacional de Energia Elétrica"

Boa — sim, existe uma forma relativamente estruturada de acessar os dados da ANEEL por API — embora nem sempre com um “end-point REST” tradicional documentado como serviço web, mas via o sistema de dados abertos da agência. Veja o que achei (e as limitações/observações pertinentes):

✅ Existe “API pública” para os dados de tarifas da ANEEL

O conjunto de dados Tarifas de aplicação das distribuidoras de energia elétrica está disponível no portal de dados abertos da ANEEL.
Dados Abertos ANEEL
+2
Dados Abertos ANEEL
+2

Na página do dataset aparece a menção “API de dados” — isto indica que os dados podem ser acessados de forma programática (automática), como em uma API.
Dados Abertos ANEEL
+1

Os formatos oferecidos incluem CSV, JSON, XML.
Dados Abertos ANEEL
+1

A infraestrutura de dados da ANEEL parece usar um sistema de catálogo compatível com CKAN — ou seja, o “back-end” de dados abertos, o que permite acesso por API.
Dados Abertos ANEEL
+1

Além disso, há pacotes de terceiros implementando acesso automatizado a esses dados. Por exemplo, o repositório dados_abertos_setor_eletrico fornece “uma interface simples em Python para acessar e baixar dados públicos do setor elétrico nos principais órgãos: CCEE, ONS e ANEEL.”
PyPI

📄 Como fazer — uso prático da API/dados abertos

Aqui está um exemplo básico de como acessar:

URL direta para o dataset: <https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica>
Dados Abertos ANEEL

Se quiser baixar os dados como CSV (ou JSON/XML), há um link de “download” do recurso: por exemplo, para CSV a URL é algo como
<https://dadosabertos.aneel.gov.br/dataset/5a583f3e-1646-4f67-bf0f-69db4203e89e/resource/fcf2906c-7c32-4b9b-a637-054e7a5234f4/download/tarifas-homologadas-distribuidoras-energia-eletrica.csv>
Dados Abertos ANEEL

Se você usar um cliente HTTP (curl, Python requests, pandas etc.), dá para consumir diretamente e tratar os dados — ou usar bibliotecas como a mencionada dados_abertos_setor_eletrico para facilitar.

⚠️ Limitações & o que confirmar

A “API” da ANEEL não aparece como um serviço REST com endpoints com filtros/pagination/documentação própria, mas sim como um portal de dados abertos via CKAN — ou seja, o acesso é mais “download de dataset” do que “consulta em endpoints com query params.”

Isso significa que, para filtros específicos ou consultas dinâmicas, talvez você precise fazer o download completo e processar localmente.

Se você quiser automação (scripts/sistema), vale validar periodicidade de atualização e se o dataset cobre tudo o que você precisa (datas de vigência, distribuidora, modalidade tarifária etc.) — o conjunto “Tarifas de aplicação das distribuidoras” parece fazer exatamente isso.
Dados Abertos ANEEL
+1

Se quiser — posso gerar para você um exemplo de script em Python que acessa a API da ANEEL e retorna a tabela de tarifas como pandas.DataFrame, já filtrando para um ano ou distribuidora. Quer que monte esse exemplo pra você?

Referência

<https://dadosabertos.aneel.gov.br/dataset/tarifas-distribuidoras-energia-eletrica>?

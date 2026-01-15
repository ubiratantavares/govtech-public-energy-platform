# Pergunta

Gere um exemplo de script em Python que acessa a API da ANEEL e retorna a tabela de tarifas como pandas.DataFrame, já filtrando para um ano ou distribuidora.

# Resposta

A seguir está um **exemplo completo em Python** que acessa a base pública de tarifas da ANEEL, baixa o dataset em CSV e retorna um **pandas.DataFrame filtrado por ano e/ou distribuidora**.

O script usa apenas `requests` + `pandas`.

---

# ✅ Exemplo de script Python para acessar tarifas da ANEEL (dados abertos)

```python
import pandas as pd
import requests
from io import StringIO

# URL oficial do recurso CSV (Tarifas de aplicação das distribuidoras – ANEEL)
# Esta URL vem do portal de dados abertos da ANEEL.
CSV_URL = "https://dadosabertos.aneel.gov.br/dataset/5a583f3e-1646-4f67-bf0f-69db4203e89e/resource/fcf2906c-7c32-4b9b-a637-054e7a5234f4/download/tarifas-homologadas-distribuidoras-energia-eletrica.csv"


def carregar_tarifas(ano=None, distribuidora=None):
    """
    Carrega o dataset de tarifas da ANEEL e permite filtrar por ano ou distribuidora.
    
    Parâmetros:
        ano (int, opcional): filtra pela 'Ano Vigência Inicial' ou 'Ano Vigência Final'
        distribuidora (str, opcional): nome ou trecho do nome da distribuidora
        
    Retorna:
        pandas.DataFrame
    """

    # --- 1) Baixar o CSV da ANEEL ---
    print("Baixando dados da ANEEL...")
    response = requests.get(CSV_URL)
    response.raise_for_status()

    # --- 2) Carregar no Pandas ---
    df = pd.read_csv(StringIO(response.text), sep=";", encoding="latin-1")

    # Normaliza nomes de colunas (opcional)
    df.columns = [c.strip() for c in df.columns]

    # --- 3) Filtros opcionais ---
    if ano:
        df = df[
            (df["Ano Vigência Inicial"] == ano)
            | (df["Ano Vigência Final"] == ano)
        ]

    if distribuidora:
        distribuidora = distribuidora.lower()
        df = df[df["Nome da Concessionária"].str.lower().str.contains(distribuidora)]

    return df


# -------------------------------
# EXEMPLOS DE USO
# -------------------------------

# 1) Filtrar por ano (ex.: 2024)
df_2024 = carregar_tarifas(ano=2024)
print("\nTarifas para o ano de 2024:")
print(df_2024.head())

# 2) Filtrar por distribuidora (ex.: 'COPEL')
df_copel = carregar_tarifas(distribuidora="copel")
print("\nTarifas da COPEL:")
print(df_copel.head())

# 3) Filtrar por ano e distribuidora ao mesmo tempo
df_aneel = carregar_tarifas(ano=2023, distribuidora="energisa")
print("\nTarifas da Energisa em 2023:")
print(df_aneel.head())
```

---

# 📌 Como o script funciona

### ✔ Faz download automático do CSV via HTTP

A URL usada é o recurso oficial do dataset de tarifas homologadas.

### ✔ Carrega o arquivo usando `pandas.read_csv()`

O delimitador é `;` e o encoding é `latin-1`, de acordo com o padrão dos datasets da ANEEL.

### ✔ Filtra dados por:

* **Ano da vigência inicial ou final**
* **Nome da distribuidora** (filtro parcial, sem case sensitive)

---

Se quiser, posso gerar também:

✅ Um script que grava os dados filtrados em CSV/Excel
✅ Um endpoint Flask ou FastAPI para consultar essas tarifas via sua própria API
✅ Um script com caching/local storage
✅ Tratamento de datas, conversão de tarifas, etc.

Deseja alguma dessas versões?

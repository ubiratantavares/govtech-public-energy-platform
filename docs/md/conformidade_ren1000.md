# Conformidade com Regras da ANEEL (REN 1.000/2021)

Este documento detalha como o **Agente de Auditoria** e o `AuditoriaService` implementam regras de conformidade baseadas na **Resolução Normativa ANEEL nº 1.000, de 7 de dezembro de 2021** (REN 1.000), que consolida as regras de prestação do serviço público de distribuição de energia elétrica.

O arquivo de referência `ren20211000.pdf` encontra-se disponível no diretório `docs/aneel/`.

## Regras Implementadas

### 1. Ultrapassagem de Demanda

**Referência na REN 1.000:**

- A resolução estabelece as regras para contratação de demanda e penalidades por ultrapassagem (Art. 292 e seguintes).
- Define que a demanda medida que exceder a demanda contratada (com tolerância, geralmente 5%) deve ser faturada com tarifa específica de ultrapassagem.

**Implementação (`RegraUltrapassagemDemanda`):**

- O sistema verifica se a fatura contém itens de demanda medida.
- Compara a demanda medida com a demanda contratada (obtida do cadastro da instalação).
- Aplica uma tolerância de 5% sobre a contratada.
- Se houver ultrapassagem, gera um alerta e estima o valor da multa.

```python
# Exemplo de lógica simplificada (src/services/audit_service.py)
limite = demanda_contratada * 1.05 # 5% tolerância
if demanda_medida > limite:
    # Gera alerta de ultrapassagem
```

### 2. Tarifa Proporcional e Componentes Tarifários

**Referência na REN 1.000:**

- Estabelece a estrutura tarifária, incluindo a separação entre TUSD (Tarifa de Uso do Sistema de Distribuição) e TE (Tarifa de Energia).
- Define a aplicação do Sistema de Bandeiras Tarifárias (Submódulo 6.8 dos PRORET, referenciado na REN 1.000).
- Regula o faturamento proporcional em casos de alteração de tarifa ou mudança de ciclo de leitura.

**Implementação (`RegraTarifaProporcional`):**

- O sistema consulta a tarifa vigente na base de dados da ANEEL (via `AneelService`) para a distribuidora e grupo tarifário (A4, B3, etc.).
- Considera a Bandeira Tarifária vigente no mês de referência.
- Realiza o cálculo do "Gross Up" de impostos (ICMS, PIS, COFINS) para chegar à tarifa final com tributos.
- Compara a tarifa calculada com a tarifa unitária cobrada na fatura.

```python
# Fórmula de validação
Tarifa Final = (TUSD + TE + Bandeira) / (1 - (ICMS + PIS + COFINS))
```

### 3. Validação de Impostos

**Contexto:**

- Embora a REN 1.000 trate da tarifa, os impostos (ICMS, PIS, COFINS) são tributos federais e estaduais que incidem sobre a conta. A auditoria verifica se as alíquotas aplicadas estão dentro de faixas aceitáveis para evitar erros grosseiros de faturamento.

**Implementação (`RegraValidacaoImpostos`):**

- Verifica se o ICMS está dentro da faixa esperada para o estado (ex: RJ geralmente 18-32%).
- Verifica se PIS/COFINS não excedem valores nominais esperados.

## Próximos Passos

Para aumentar a conformidade, planeja-se implementar:

- **Devolução em Dobro (Art. 323):** Identificar cobranças indevidas recorrentes que ensejariam devolução em dobro.
- **Compensação por Violação de Indicadores (DIC/FIC/DMIC):** Auditar se os créditos por violação de continuidade estão sendo creditados corretamente quando os limites são excedidos.

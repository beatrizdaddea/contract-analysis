# Assistente de Análise de Contratos — BLIS 2026

Benchmark de estratégias de prompt para análise jurídica de contratos usando a API OpenRouter.

O sistema executa **4 estratégias de prompt** sobre o mesmo contrato e exibe as respostas comparadas no terminal, além de salvar um relatório Markdown.

| Estratégia | Descrição |
|---|---|
| **Zero-Shot** | Mensagem direta sem contexto adicional |
| **Few-Shot** | Dois exemplos trabalhados de cláusulas abusivas antes do contrato real |
| **Com Persona** | Sistema assume papel de advogado especialista em CDC/Código Civil/STJ |
| **Instrução Estruturada** | Roteiro passo a passo (5 etapas) com chain-of-thought |

---

## Pré-requisitos

- [Python 3.13+](https://www.python.org/downloads/)
- [UV](https://docs.astral.sh/uv/getting-started/installation/) instalado

---

## Configuração do Ambiente

### 1. Copie o arquivo de exemplo e preencha sua chave

```bash
cp .env.example .env
```

Edite `.env` e substitua o valor de `OPENROUTER_API_KEY` pela sua chave real:

```env
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
MODEL_ID=google/gemma-3n-e2b-it:free
REPORTS_DIR=reports
```

Obtenha uma chave gratuita em <https://openrouter.ai/keys>.

### 2. Instale as dependências

```bash
uv sync
```

Para instalar também as dependências de desenvolvimento (testes):

```bash
uv sync --extra dev
```

---

## Execução

```bash
uv run contract-analysis strategies
```

Cole ou digite o texto do contrato no terminal. Quando terminar, insira uma linha
contendo somente `---` e pressione Enter.

### Usando redirecionamento de arquivo

```powershell
Get-Content meu_contrato.txt | uv run contract-analysis strategies
```

### Saída

- Os resultados das 4 estratégias são exibidos em painéis coloridos no terminal.
- Um relatório Markdown é salvo automaticamente em `reports/analise_contrato_YYYYMMDD_HHMMSS.md`.

---

## Estrutura do Projeto

```
contract-analysis/
├── .env                        # Variáveis de ambiente (não versionado)
├── .env.example                # Modelo do .env
├── pyproject.toml              # Dependências e scripts UV
├── main.py                     # Ponto de entrada alternativo
├── reports/                    # Relatórios Markdown gerados
└── src/
    └── contract_analysis/
        ├── cli.py              # Interface Typer (entry point principal)
        ├── config.py           # Carregamento do .env / settings
        ├── schemas.py          # Modelos Pydantic
        ├── benchmark/
        │   └── runner.py       # Orchestrador do benchmark
        ├── llm/
        │   └── client.py       # Wrapper OpenRouter (openai SDK)
        ├── prompts/
        │   ├── zero_shot.py
        │   ├── few_shot.py
        │   ├── persona.py
        │   └── structured.py
        └── utils/
            └── report.py       # Gerador de relatório Markdown
```

---

## Testes

```bash
uv run pytest
```

---

## Modelo Padrão

`google/gemma-3n-e2b-it:free` — gratuito na OpenRouter. Substitua `MODEL_ID` no `.env`
para usar qualquer modelo compatível com a API OpenAI Chat Completions.

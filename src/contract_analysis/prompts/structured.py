"""
structured.py — Estratégia Com Instrução Estruturada (Chain-of-Thought)

Fornece um roteiro passo a passo explícito que guia o modelo através de
etapas sequenciais de análise, forçando raciocínio encadeado (CoT).
"""

from __future__ import annotations


STRATEGY_NAME = "structured"
STRATEGY_LABEL = "Instrução Estruturada (passo a passo)"

_SYSTEM_INSTRUCTION = """\
Você é um analisador jurídico de contratos. Ao receber um contrato, siga \
OBRIGATORIAMENTE as etapas abaixo, na ordem indicada, e numere cada seção \
na resposta.

ETAPA 1 — IDENTIFICAÇÃO DAS PARTES
- Liste cada parte contratante, seu papel (contratante/contratado/consumidor/fornecedor) \
e as obrigações principais que assumem.

ETAPA 2 — MAPEAMENTO DE OBRIGAÇÕES
- Para cada parte, liste as obrigações pecuniárias (valores, prazos, multas) e \
obrigações de fazer/não fazer relevantes.

ETAPA 3 — CLASSIFICAÇÃO DE CLÁUSULAS
Para cada cláusula identificada como relevante, atribua uma categoria:
  [ABUSIVA]   — viola CDC, Código Civil ou jurisprudência dominante.
  [RISCO]     — válida, mas desvantajosa para uma das partes.
  [VÁLIDA]    — equilibrada e conforme a legislação.
Justifique brevemente cada classificação.

ETAPA 4 — SUGESTÕES DE REDAÇÃO
- Para cada cláusula [ABUSIVA] ou [RISCO], proponha uma redação alternativa mais \
equilibrada.

ETAPA 5 — AVALIAÇÃO GLOBAL
- Dê uma nota de risco geral: BAIXO / MÉDIO / ALTO.
- Liste os 3 principais pontos de atenção do contrato.
- Recomende se o contrato deve ser: assinado como está / negociado / recusado.
"""


def build_messages(contract: str) -> list[dict]:
    """Constrói as mensagens para a estratégia de instrução estruturada."""
    user_content = (
        "Analise o contrato abaixo seguindo exatamente as 5 etapas do roteiro.\n\n"
        f"CONTRATO:\n{contract}"
    )
    return [
        {"role": "system", "content": _SYSTEM_INSTRUCTION},
        {"role": "user", "content": user_content},
    ]

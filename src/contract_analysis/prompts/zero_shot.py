"""
zero_shot.py — Estratégia Zero-Shot

Envia uma única mensagem de usuário sem exemplos nem persona.
O modelo usa apenas seu conhecimento pré-treinado para analisar o contrato.
"""

from __future__ import annotations


STRATEGY_NAME = "zero_shot"
STRATEGY_LABEL = "Zero-Shot"


def build_messages(contract: str) -> list[dict]:
    """Constrói as mensagens para a estratégia zero-shot."""
    prompt = (
        "Analise o seguinte contrato e identifique:\n"
        "1. As partes envolvidas e suas obrigações principais.\n"
        "2. Cláusulas potencialmente abusivas ou prejudiciais ao consumidor/parte mais fraca.\n"
        "3. Riscos jurídicos relevantes.\n"
        "4. Sugestões de melhoria ou negociação.\n\n"
        f"CONTRATO:\n{contract}"
    )
    return [
        {"role": "user", "content": prompt},
    ]

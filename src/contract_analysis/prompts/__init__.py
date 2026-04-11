"""
prompts/__init__.py — Registro central das estratégias de prompt.

Importa os quatro módulos de estratégia e os expõe via o dicionário
`STRATEGIES`, mapeando nome da estratégia → (label, build_messages).
"""

from __future__ import annotations

from typing import Callable

from contract_analysis.prompts import few_shot, persona, structured, zero_shot

# Tipo de um builder de mensagens
MessageBuilder = Callable[[str], list[dict]]

# Registro ordenado: chave → (rótulo legível, função construtora)
STRATEGIES: dict[str, tuple[str, MessageBuilder]] = {
    zero_shot.STRATEGY_NAME: (zero_shot.STRATEGY_LABEL, zero_shot.build_messages),
    few_shot.STRATEGY_NAME: (few_shot.STRATEGY_LABEL, few_shot.build_messages),
    persona.STRATEGY_NAME: (persona.STRATEGY_LABEL, persona.build_messages),
    structured.STRATEGY_NAME: (structured.STRATEGY_LABEL, structured.build_messages),
}

__all__ = ["STRATEGIES", "MessageBuilder"]

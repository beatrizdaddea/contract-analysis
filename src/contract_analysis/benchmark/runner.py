"""
runner.py — Orquestrador do benchmark de estratégias de prompt.

Itera sobre todas as estratégias registradas em `STRATEGIES`, chama o
cliente LLM para cada uma, mede o tempo de resposta e retorna um
`BenchmarkReport` completo.
"""

from __future__ import annotations

import json
import time

from contract_analysis.llm.client import call
from contract_analysis.prompts import STRATEGIES
from contract_analysis.schemas import BenchmarkReport, PromptResult


def run(contract: str) -> BenchmarkReport:
    """
    Executa as quatro estratégias de prompt sobre `contract`.

    Parâmetros
    ----------
    contract:
        Texto bruto do contrato a ser analisado.

    Retorna
    -------
    BenchmarkReport
        Relatório com os resultados de todas as estratégias.
    """
    report = BenchmarkReport(contract_text=contract)

    for strategy_name, (label, build_messages) in STRATEGIES.items():
        messages = build_messages(contract)

        # Serializa o prompt completo para registrar no relatório
        prompt_used = _serialise_prompt(messages)

        start = time.monotonic()
        error: str | None = None
        response = ""

        try:
            response = call(messages)
        except RuntimeError as exc:
            error = str(exc)

        elapsed = round(time.monotonic() - start, 2)

        report.results.append(
            PromptResult(
                strategy=strategy_name,
                prompt_used=prompt_used,
                response=response,
                elapsed_seconds=elapsed,
                error=error,
            )
        )

    return report


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _serialise_prompt(messages: list[dict]) -> str:
    """Converte a lista de mensagens em uma string legível para o relatório."""
    parts: list[str] = []
    for msg in messages:
        role = msg.get("role", "unknown").upper()
        content = msg.get("content", "")
        parts.append(f"[{role}]\n{content}")
    return "\n\n---\n\n".join(parts)

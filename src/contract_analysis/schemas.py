"""
schemas.py — Modelos Pydantic que representam os dados do benchmark.

PromptResult  : resultado de uma estratégia de prompt individual.
BenchmarkReport: agregação de todos os resultados de uma execução.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PromptResult(BaseModel):
    """Resultado de uma única estratégia de prompt."""

    strategy: str = Field(..., description="Nome da estratégia (ex.: zero_shot)")
    prompt_used: str = Field(..., description="Texto completo do prompt enviado ao modelo")
    response: str = Field(default="", description="Resposta gerada pelo modelo")
    elapsed_seconds: float = Field(default=0.0, description="Tempo de resposta em segundos")
    error: Optional[str] = Field(default=None, description="Mensagem de erro, se houver")

    @property
    def success(self) -> bool:
        return self.error is None


class BenchmarkReport(BaseModel):
    """Relatório completo de uma execução de benchmark."""

    contract_text: str = Field(..., description="Texto bruto do contrato analisado")
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="Data/hora da execução",
    )
    results: list[PromptResult] = Field(
        default_factory=list,
        description="Lista de resultados por estratégia",
    )

"""
config.py — Carrega variáveis de ambiente do arquivo .env e expõe um
objeto `settings` imutável que todos os módulos importam.
"""

from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv
import os

# Resolve o .env na raiz do projeto (dois níveis acima de src/contract_analysis/)
_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_ROOT / ".env")


class _Settings:
    """Configurações globais carregadas uma única vez na importação."""

    def __init__(self) -> None:
        api_key = os.getenv("OPENROUTER_API_KEY", "").strip()
        if not api_key:
            raise EnvironmentError(
                "OPENROUTER_API_KEY não encontrada. "
                "Copie .env.example para .env e preencha a chave."
            )
        self.api_key: str = api_key
        self.base_url: str = os.getenv(
            "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
        ).rstrip("/")
        self.model_id: str = os.getenv(
            "MODEL_ID", "google/gemma-3n-e2b-it:free"
        )
        self.reports_dir: Path = _ROOT / os.getenv("REPORTS_DIR", "reports")


# Singleton — importado pelos demais módulos
settings = _Settings()

"""
Ponto de entrada alternativo para execução direta via `python main.py`.
O entry point principal é `contract-analysis` definido em pyproject.toml.
"""

from contract_analysis.cli import app

if __name__ == "__main__":
    app()

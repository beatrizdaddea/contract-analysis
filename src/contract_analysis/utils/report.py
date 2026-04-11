"""
report.py — Geração de relatório Markdown a partir de um BenchmarkReport.

O arquivo gerado contém:
  - Título e data/hora da execução.
  - Trecho do contrato analisado.
  - Uma seção por estratégia com prompt utilizado, resposta e tempo de resposta.
"""

from __future__ import annotations

from pathlib import Path

from contract_analysis.prompts import STRATEGIES
from contract_analysis.schemas import BenchmarkReport, PromptResult

# Número máximo de caracteres do contrato exibidos no cabeçalho do relatório
_CONTRACT_PREVIEW_CHARS = 500


def save(report: BenchmarkReport, output_dir: Path) -> Path:
    """
    Serializa `report` como Markdown e salva em `output_dir`.

    Parâmetros
    ----------
    report:
        Relatório completo gerado pelo benchmark runner.
    output_dir:
        Diretório onde o arquivo será criado. Criado automaticamente se
        não existir.

    Retorna
    -------
    Path
        Caminho absoluto do arquivo Markdown gerado.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    # Nome do arquivo baseado no timestamp, compatível com Windows
    ts = report.timestamp.strftime("%Y%m%d_%H%M%S")
    file_path = output_dir / f"analise_contrato_{ts}.md"

    content = _build_markdown(report)
    file_path.write_text(content, encoding="utf-8")
    return file_path


# ---------------------------------------------------------------------------
# Helpers privados
# ---------------------------------------------------------------------------

def _build_markdown(report: BenchmarkReport) -> str:
    ts_fmt = report.timestamp.strftime("%d/%m/%Y às %H:%M:%S")

    # Trecho do contrato para o cabeçalho
    preview = report.contract_text[:_CONTRACT_PREVIEW_CHARS]
    if len(report.contract_text) > _CONTRACT_PREVIEW_CHARS:
        preview += "\n\n*[...contrato truncado para exibição...]*"

    lines: list[str] = [
        "# Relatório de Análise de Contratos — BLIS 2026",
        "",
        f"**Data/hora:** {ts_fmt}  ",
        f"**Modelo:** vide configuração `.env` (`MODEL_ID`)",
        f"**Estratégias executadas:** {len(report.results)}",
        "",
        "---",
        "",
        "## Contrato Analisado",
        "",
        "```",
        preview,
        "```",
        "",
        "---",
        "",
        "## Resultados por Estratégia",
        "",
    ]

    for result in report.results:
        label = _get_label(result.strategy)
        lines += _build_strategy_section(result, label)

    lines += [
        "---",
        "",
        "*Relatório gerado automaticamente pelo Assistente de Análise de Contratos — BLIS 2026.*",
    ]

    return "\n".join(lines)


def _get_label(strategy_name: str) -> str:
    """Retorna o rótulo legível da estratégia ou o nome bruto se não encontrado."""
    entry = STRATEGIES.get(strategy_name)
    return entry[0] if entry else strategy_name


def _build_strategy_section(result: PromptResult, label: str) -> list[str]:
    status_icon = "✅" if result.success else "❌"
    elapsed_fmt = f"{result.elapsed_seconds:.2f}s"

    lines: list[str] = [
        f"### {status_icon} {label}",
        "",
        f"**Tempo de resposta:** {elapsed_fmt}",
        "",
    ]

    if result.error:
        lines += [
            "> **Erro ao chamar a API:**",
            f"> {result.error}",
            "",
        ]
    else:
        lines += [
            "#### Resposta do Modelo",
            "",
            result.response,
            "",
        ]

    lines += [
        "<details>",
        "<summary>Ver prompt utilizado</summary>",
        "",
        "```",
        result.prompt_used,
        "```",
        "",
        "</details>",
        "",
        "---",
        "",
    ]

    return lines

"""
cli.py — Interface de linha de comando (CLI) do Assistente de Análise de Contratos.

Comandos disponíveis:
  strategies   Lê um contrato do terminal, executa as 4 estratégias de prompt
               e exibe os resultados; gera relatório Markdown em reports/.

Uso:
    uv run contract-analysis strategies
"""

from __future__ import annotations

import sys

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.rule import Rule
from rich.text import Text

from contract_analysis.benchmark.runner import run
from contract_analysis.config import settings
from contract_analysis.prompts import STRATEGIES
from contract_analysis.utils.report import save

app = typer.Typer(
    name="contract-analysis",
    help="Assistente de Análise de Contratos — BLIS 2026",
    add_completion=False,
    no_args_is_help=True,
)
console = Console()

# Sentinel que indica fim da entrada do contrato no modo interativo
_INPUT_SENTINEL = "---"


@app.command()
def strategies() -> None:
    """
    Lê um contrato via teclado e executa as 4 estratégias de prompt.

    Cole ou digite o texto do contrato e pressione Enter em uma linha
    contendo apenas '---' para confirmar. O sistema executará as
    estratégias e exibirá os resultados comparados no terminal.
    Ao final, salva um relatório em Markdown na pasta reports/.
    """
    console.print(
        Panel(
            "[bold cyan]Assistente de Análise de Contratos[/bold cyan]\n"
            "[dim]BLIS 2026 — Benchmark de Estratégias de Prompt[/dim]",
            expand=False,
        )
    )
    console.print()

    # ------------------------------------------------------------------
    # 1. Leitura do contrato
    # ------------------------------------------------------------------
    console.print(
        "[bold]Cole ou digite o texto do contrato abaixo.[/bold]\n"
        f"[dim]Quando terminar, pressione Enter e insira uma linha contendo "
        f"somente [bold]{_INPUT_SENTINEL}[/bold] para confirmar.[/dim]\n"
    )

    lines: list[str] = []
    try:
        while True:
            line = input()
            if line.strip() == _INPUT_SENTINEL:
                break
            lines.append(line)
    except EOFError:
        # Suporte a redirecionamento de arquivo: uv run ... < contrato.txt
        pass

    contract = "\n".join(lines).strip()

    if not contract:
        console.print("[bold red]Nenhum texto de contrato foi fornecido. Encerrando.[/bold red]")
        raise typer.Exit(code=1)

    console.print()
    console.print(Rule("[dim]Contrato recebido[/dim]"))
    preview = contract[:300] + ("…" if len(contract) > 300 else "")
    console.print(f"[dim]{preview}[/dim]")
    console.print()

    # ------------------------------------------------------------------
    # 2. Execução das estratégias
    # ------------------------------------------------------------------
    strategy_count = len(STRATEGIES)
    console.print(
        f"[bold green]Iniciando benchmark com {strategy_count} estratégias...[/bold green]\n"
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
        console=console,
    ) as progress:
        task = progress.add_task("Chamando a API OpenRouter...", total=None)
        report = run(contract)
        progress.update(task, description="Concluído!")

    # ------------------------------------------------------------------
    # 3. Exibição dos resultados
    # ------------------------------------------------------------------
    console.print(Rule("[bold]Resultados por Estratégia[/bold]"))
    console.print()

    for result in report.results:
        label = STRATEGIES[result.strategy][0]
        elapsed_text = f"[dim]⏱ {result.elapsed_seconds:.2f}s[/dim]"

        if result.error:
            body = Text(f"❌ Erro: {result.error}", style="bold red")
        else:
            body = Markdown(result.response)

        console.print(
            Panel(
                body,
                title=f"[bold yellow]{label}[/bold yellow]",
                subtitle=elapsed_text,
                expand=True,
                border_style="blue",
            )
        )
        console.print()

    # ------------------------------------------------------------------
    # 4. Salvar relatório
    # ------------------------------------------------------------------
    report_path = save(report, settings.reports_dir)
    console.print(
        Panel(
            f"[bold green]Relatório salvo em:[/bold green]\n{report_path}",
            expand=False,
            border_style="green",
        )
    )

@app.command()
def info() -> None:
    """Exibe as configurações ativas (modelo, URL base, diretório de relatórios)."""
    from contract_analysis.config import settings  # noqa: PLC0415

    console.print(
        Panel(
            f"[bold]Modelo:[/bold] {settings.model_id}\n"
            f"[bold]Base URL:[/bold] {settings.base_url}\n"
            f"[bold]Relatórios em:[/bold] {settings.reports_dir}",
            title="[bold cyan]Configuração Ativa[/bold cyan]",
            expand=False,
        )
    )
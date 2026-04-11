"""
client.py — Wrapper sobre o SDK oficial da OpenAI apontado para o
endpoint compatível da OpenRouter.

Uso:
    from contract_analysis.llm.client import call

    resposta = call(messages=[{"role": "user", "content": "Olá"}])
"""

from __future__ import annotations

import time
from typing import Any

from openai import OpenAI, RateLimitError, APIStatusError, APIConnectionError

from contract_analysis.config import settings

# Cliente reutilizável — inicializado uma vez por processo
_client = OpenAI(
    api_key=settings.api_key,
    base_url=settings.base_url,
)

# Número máximo de tentativas (inclui retry de system→user e rate-limit)
_MAX_RETRIES = 4
_RETRY_DELAY_SECONDS = 10


def call(messages: list[dict[str, Any]], *, model: str | None = None) -> str:
    """
    Envia `messages` ao modelo e retorna o texto da resposta.

    Se o modelo não suportar o papel `system` (ex.: Gemma via Google AI Studio),
    realiza automaticamente uma segunda tentativa mesclando as mensagens de
    sistema na primeira mensagem de usuário.

    Parâmetros
    ----------
    messages:
        Lista de dicts no formato OpenAI Chat Completions
        (ex.: [{"role": "user", "content": "..."}]).
    model:
        ID do modelo a usar. Usa `settings.model_id` por padrão.

    Retorna
    -------
    str
        Texto da resposta do modelo.

    Levanta
    -------
    RuntimeError
        Em caso de erro de autenticação, erro de API não recuperável
        ou esgotamento das tentativas de rate-limit.
    """
    model_id = model or settings.model_id
    current_messages = list(messages)

    for attempt in range(1, _MAX_RETRIES + 1):
        try:
            completion = _client.chat.completions.create(
                model=model_id,
                messages=current_messages,  # type: ignore[arg-type]
            )
            content = completion.choices[0].message.content or ""
            return content.strip()

        except RateLimitError:
            if attempt < _MAX_RETRIES:
                time.sleep(_RETRY_DELAY_SECONDS * attempt)
                continue
            raise RuntimeError(
                f"Rate limit atingido após {_MAX_RETRIES} tentativas. "
                "Aguarde alguns minutos antes de tentar novamente."
            )

        except APIStatusError as exc:
            # Alguns modelos (ex.: Gemma via Google AI Studio) não aceitam a
            # role 'system'. Detectamos o erro e tentamos novamente mesclando
            # as mensagens de sistema na primeira mensagem de usuário.
            error_body = str(getattr(exc, "body", "") or exc.message)
            if (
                exc.status_code == 400
                and "Developer instruction is not enabled" in error_body
                and any(m.get("role") == "system" for m in current_messages)
            ):
                current_messages = _merge_system_into_user(current_messages)
                continue  # tenta novamente sem system

            # 401 Unauthorized → chave inválida, não adianta tentar de novo
            if exc.status_code == 401:
                raise RuntimeError(
                    "Chave de API inválida (401 Unauthorized). "
                    "Verifique OPENROUTER_API_KEY no arquivo .env."
                ) from exc
            raise RuntimeError(
                f"Erro da API OpenRouter (HTTP {exc.status_code}): {exc.message}"
            ) from exc

        except APIConnectionError as exc:
            raise RuntimeError(
                f"Falha de conexão com a API OpenRouter: {exc}"
            ) from exc

    raise RuntimeError("Número máximo de tentativas esgotado.")


# ---------------------------------------------------------------------------
# Helpers privados
# ---------------------------------------------------------------------------

def _merge_system_into_user(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Converte mensagens com role='system' em prefixo da primeira mensagem
    de usuário subsequente. Necessário para modelos que não aceitam system.

    Exemplo de transformação:
        [system: "Você é..."], [user: "Analise..."]
        → [user: "Você é...\n\n---\n\nAnalise..."]
    """
    result: list[dict[str, Any]] = []
    pending_system: list[str] = []

    for msg in messages:
        if msg.get("role") == "system":
            pending_system.append(msg.get("content", ""))
        elif msg.get("role") == "user" and pending_system:
            # Injeta o conteúdo do sistema como preâmbulo do user
            system_preamble = "\n\n".join(pending_system)
            merged = f"{system_preamble}\n\n---\n\n{msg.get('content', '')}"
            result.append({"role": "user", "content": merged})
            pending_system = []
        else:
            result.append(msg)

    # Sistema sem user subsequente (raro) — descarta silenciosamente
    return result


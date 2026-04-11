"""
few_shot.py — Estratégia Few-Shot

Apresenta dois exemplos trabalhados de cláusulas abusivas antes de pedir
ao modelo que analise o contrato real. Os exemplos seguem o padrão:
contrato → análise de cláusula → sugestão.
"""

from __future__ import annotations


STRATEGY_NAME = "few_shot"
STRATEGY_LABEL = "Few-Shot (com exemplos)"

# ---------------------------------------------------------------------------
# Exemplos de demonstração (shot examples)
# ---------------------------------------------------------------------------

_EXAMPLE_1_USER = """\
Analise a seguinte cláusula contratual e indique se é abusiva, explicando o motivo \
e sugerindo uma redação alternativa.

CLÁUSULA: "Fica eleito o Foro da Comarca de São Paulo para dirimir \
quaisquer questões oriundas do presente contrato, renunciando as partes \
a qualquer outro, por mais privilegiado que seja."
"""

_EXAMPLE_1_ASSISTANT = """\
CLASSIFICAÇÃO: Potencialmente abusiva (dependendo do contexto).

ANÁLISE: Em contratos de consumo, cláusulas de eleição de foro que dificultem o \
acesso à justiça do consumidor são consideradas nulas pelo art. 51, IV do CDC e pela \
Súmula 381 do STJ. Se a parte mais fraca residir em comarca diferente de São Paulo, \
a cláusula pode ser abusiva.

SUGESTÃO: "Fica eleito o foro do domicílio do consumidor/contratante para dirimir \
quaisquer questões oriundas do presente contrato, nos termos do art. 101, I do CDC."
"""

_EXAMPLE_2_USER = """\
Analise a seguinte cláusula contratual e indique se é abusiva, explicando o motivo \
e sugerindo uma redação alternativa.

CLÁUSULA: "O presente contrato será renovado automaticamente por igual período, \
salvo manifestação contrária da CONTRATANTE com antecedência mínima de 90 (noventa) \
dias, por escrito e mediante registro em cartório."
"""

_EXAMPLE_2_ASSISTANT = """\
CLASSIFICAÇÃO: Abusiva.

ANÁLISE: A renovação automática combinada com prazo de notificação excessivo (90 dias) \
e exigência de reconhecimento em cartório cria barreira desproporcional ao distrato. \
O STJ entende que cláusulas que dificultam o exercício de direitos do consumidor \
são nulas (art. 51, XV do CDC). A exigência cartorária é desnecessária e onerosa.

SUGESTÃO: "O presente contrato poderá ser renovado mediante acordo entre as partes. \
Qualquer das partes poderá notificar a outra sobre o não interesse na renovação com \
antecedência mínima de 30 (trinta) dias, por qualquer meio de comunicação escrita."
"""


def build_messages(contract: str) -> list[dict]:
    """Constrói as mensagens para a estratégia few-shot."""
    system_content = (
        "Você é um analisador jurídico de contratos. "
        "Responda sempre em português, de forma estruturada e objetiva."
    )
    final_user = (
        "Agora analise o contrato completo abaixo. Para cada cláusula relevante, "
        "indique: classificação (abusiva / válida / risco), análise jurídica e "
        "sugestão de melhoria. Ao final, faça um resumo dos riscos globais.\n\n"
        f"CONTRATO:\n{contract}"
    )
    return [
        {"role": "system", "content": system_content},
        {"role": "user", "content": _EXAMPLE_1_USER},
        {"role": "assistant", "content": _EXAMPLE_1_ASSISTANT},
        {"role": "user", "content": _EXAMPLE_2_USER},
        {"role": "assistant", "content": _EXAMPLE_2_ASSISTANT},
        {"role": "user", "content": final_user},
    ]

"""
Versão com o pacote oficial `crewai` (opcional).

Ativação:
    pip install -r requirements-crewai.txt
    defina CREWAI_LLM (ex.: "openai/gpt-4o-mini" ou "anthropic/<modelo>")
    e a chave do provedor (OPENAI_API_KEY ou ANTHROPIC_API_KEY).

Sem o pacote ou sem chave, o dashboard usa o núcleo offline (crew/core.py).
"""
from __future__ import annotations

import os


def disponivel() -> bool:
    try:
        import crewai  # noqa: F401
    except Exception:
        return False
    return bool(os.getenv("CREWAI_LLM")) and bool(
        os.getenv("OPENAI_API_KEY") or os.getenv("ANTHROPIC_API_KEY"))


def pesquisa_redacao_real(tema: str) -> dict:
    from crewai import LLM, Agent, Crew, Process, Task

    llm = LLM(model=os.environ["CREWAI_LLM"])
    pesquisador = Agent(role="Pesquisador Sênior",
                        goal="Levantar fatos confiáveis sobre {tema}",
                        backstory="Especialista em pesquisa técnica.", llm=llm)
    redator = Agent(role="Redator Técnico",
                    goal="Escrever um artigo claro em português sobre {tema}",
                    backstory="Escreve para o LinkedIn há anos.", llm=llm)
    editor = Agent(role="Editor", goal="Revisar e aprovar o texto final",
                   backstory="Cuida da qualidade e da clareza.", llm=llm)
    t1 = Task(description="Liste de 4 a 6 fatos principais sobre {tema}.",
              expected_output="Lista de fatos em tópicos", agent=pesquisador)
    t2 = Task(description="Escreva um artigo curto sobre {tema} usando os fatos.",
              expected_output="Artigo em Markdown", agent=redator, context=[t1])
    t3 = Task(description="Revise o artigo, corrigindo clareza e gramática.",
              expected_output="Artigo final revisado", agent=editor, context=[t2])
    crew = Crew(agents=[pesquisador, redator, editor], tasks=[t1, t2, t3],
                process=Process.sequential, verbose=False)
    out = crew.kickoff(inputs={"tema": tema})
    return {
        "raw": out.raw,
        "log": ["🚀 Executado com o pacote oficial crewai e LLM real."],
        "tasks_output": [{"description": t.description, "agent": t.agent,
                          "raw": t.raw, "seconds": None} for t in out.tasks_output],
    }

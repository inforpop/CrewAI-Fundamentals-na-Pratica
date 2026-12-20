"""
Projetos práticos da aba Computação Clássica.

1. Crew de Pesquisa e Redação  (processo sequencial, 3 agentes, ferramenta)
2. Crew de Análise de Dados     (processo sequencial, ferramentas numéricas)
3. Crew Hierárquica de Atendimento (gerente delega para especialistas)
"""
from __future__ import annotations

import statistics as st

from .core import Agent, Crew, Process, Task, tool

# ==========================================================================
# Ferramentas
# ==========================================================================
BASE = {
    "crewai": [
        "CrewAI é um framework Python de código aberto para orquestrar equipes de agentes de IA.",
        "Os blocos fundamentais são Agent, Task, Crew, Process e Tools.",
        "Cada agente tem papel (role), objetivo (goal) e história (backstory).",
        "O processo pode ser sequencial ou hierárquico, com um agente gerente.",
    ],
    "agentes": [
        "Um agente de IA percebe o ambiente, decide e age para atingir um objetivo.",
        "Agentes usam ferramentas para buscar dados, calcular e executar ações.",
        "Sistemas multiagente dividem um problema grande entre especialistas.",
    ],
    "python": [
        "Python é a linguagem mais usada em ciência de dados e IA.",
        "Bibliotecas como NumPy, Pandas e Flask aceleram o desenvolvimento.",
    ],
    "quantica": [
        "Computação quântica usa qubits, que podem estar em superposição.",
        "Algoritmos como Grover e QAOA exploram interferência quântica.",
        "Simuladores de vetor de estado permitem estudar circuitos num computador clássico.",
    ],
    "flask": [
        "Flask é um microframework web em Python, leve e flexível.",
        "Com Flask é simples expor dashboards e APIs REST.",
    ],
    "heroku": [
        "Heroku é uma plataforma em nuvem para implantar aplicações com git push.",
        "Um Procfile com gunicorn define como a aplicação web é iniciada.",
    ],
}
SINONIMOS = {"quântica": "quantica", "quantum": "quantica", "agente": "agentes",
             "crew": "crewai", "ia": "agentes"}


@tool("base_de_conhecimento")
def base_de_conhecimento(tema: str) -> list[str]:
    """Busca fatos sobre um tema numa base de conhecimento local."""
    fatos: list[str] = []
    for palavra in tema.lower().replace(",", " ").split():
        chave = SINONIMOS.get(palavra, palavra)
        for f in BASE.get(chave, []):
            if f not in fatos:
                fatos.append(f)
    return fatos or [f"Nenhum fato local sobre '{tema}'. Base cobre: {', '.join(BASE)}."]


@tool("estatisticas")
def estatisticas(valores: list[float]) -> dict:
    """Calcula média, mediana, desvio padrão, mínimo e máximo."""
    return {
        "media": round(st.mean(valores), 2),
        "mediana": round(st.median(valores), 2),
        "desvio": round(st.pstdev(valores), 2),
        "minimo": min(valores),
        "maximo": max(valores),
    }


@tool("regressao_linear")
def regressao_linear(valores: list[float]) -> dict:
    """Ajusta y = a + b·x por mínimos quadrados."""
    n = len(valores)
    xs = list(range(n))
    mx, my = st.mean(xs), st.mean(valores)
    sxx = sum((x - mx) ** 2 for x in xs) or 1
    b = sum((x - mx) * (y - my) for x, y in zip(xs, valores)) / sxx
    a = my - b * mx
    return {"a": round(a, 4), "b": round(b, 4)}


# ==========================================================================
# Projeto 1 — Pesquisa e Redação
# ==========================================================================
def _pesquisador(ag, task, ctx, inputs):
    fatos = ag.use_tool("base_de_conhecimento", inputs.get("tema", ""))
    return "\n".join(f"• {f}" for f in fatos)


def _redator(ag, task, ctx, inputs):
    tema = inputs.get("tema", "o tema")
    linhas = [l.lstrip("• ") for l in ctx.splitlines() if l.strip()]
    corpo = " ".join(linhas)
    return (f"# {tema[:1].upper() + tema[1:]}: o essencial\n\n"
            f"Este artigo resume o que você precisa saber sobre {tema}. {corpo}\n\n"
            f"Em resumo: dominar {tema} abre caminho para projetos práticos em Python.")


def _editor(ag, task, ctx, inputs):
    palavras = len(ctx.split())
    frases = max(1, ctx.count("."))
    texto = ctx.replace("  ", " ")
    nota = "✔ legibilidade boa" if palavras / frases < 25 else "⚠ frases longas"
    return f"{texto}\n\n---\nRevisão do editor: {palavras} palavras, {frases} frases, {nota}."


def projeto_pesquisa_redacao(tema: str) -> dict:
    pesquisador = Agent("Pesquisador Sênior", "Levantar fatos confiáveis sobre {tema}",
                        "Especialista em pesquisa técnica.", tools=[base_de_conhecimento],
                        brain=_pesquisador)
    redator = Agent("Redator Técnico", "Transformar fatos em um artigo claro",
                    "Escreve para o LinkedIn há anos.", brain=_redator)
    editor = Agent("Editor", "Revisar e aprovar o texto final",
                   "Cuida da qualidade e da clareza.", brain=_editor)
    t1 = Task("Pesquisar os principais fatos sobre {tema}", "Lista de fatos", pesquisador)
    t2 = Task("Escrever um artigo sobre {tema}", "Artigo em Markdown", redator, context=[t1])
    t3 = Task("Revisar o artigo sobre {tema}", "Artigo revisado", editor, context=[t2])
    crew = Crew([pesquisador, redator, editor], [t1, t2, t3], Process.sequential)
    return crew.kickoff(inputs={"tema": tema}).to_dict()


# ==========================================================================
# Projeto 2 — Análise de Dados
# ==========================================================================
def _analista(ag, task, ctx, inputs):
    v = inputs["valores"]
    e = ag.use_tool("estatisticas", v)
    r = ag.use_tool("regressao_linear", v)
    inputs["_stats"], inputs["_reg"] = e, r
    tendencia = "alta" if r["b"] > 0 else "queda" if r["b"] < 0 else "estável"
    return (f"Média {e['media']}, mediana {e['mediana']}, desvio {e['desvio']}, "
            f"faixa {e['minimo']}–{e['maximo']}. Tendência de {tendencia} "
            f"({r['b']:+.2f} por período).")


def _previsor(ag, task, ctx, inputs):
    r, n = inputs["_reg"], len(inputs["valores"])
    prev = [round(r["a"] + r["b"] * (n + k), 2) for k in range(3)]
    inputs["_prev"] = prev
    return f"Previsão para os próximos 3 períodos: {prev}."


def _relator(ag, task, ctx, inputs):
    return ("Relatório executivo\n"
            f"1) Diagnóstico: {inputs['_ctx_analise']}\n"
            f"2) Projeção: {ctx}\n"
            "3) Recomendação: acompanhar a tendência mensalmente e revisar metas.")


def projeto_analise_dados(valores: list[float]) -> dict:
    analista = Agent("Analista de Dados", "Descrever os dados", "Cientista de dados.",
                     tools=[estatisticas, regressao_linear], brain=_analista)
    previsor = Agent("Previsor", "Projetar valores futuros", "Especialista em séries.",
                     brain=_previsor)
    t1 = Task("Analisar a série de vendas", "Estatísticas", analista)

    def brain_relator(ag, t, ctx, inp):
        inp["_ctx_analise"] = t1.output.raw if t1.output else ""
        return _relator(ag, t, ctx, inp)
    relator = Agent("Relator", "Escrever o relatório", "Comunica resultados ao negócio.",
                    brain=brain_relator)
    t2 = Task("Prever os próximos períodos", "Previsão", previsor, context=[t1])
    t3 = Task("Escrever relatório executivo", "Relatório", relator, context=[t2])
    inputs = {"valores": valores}
    crew = Crew([analista, previsor, relator], [t1, t2, t3])
    out = crew.kickoff(inputs=inputs).to_dict()
    n = len(valores)
    r = inputs["_reg"]
    out["grafico"] = {
        "labels": [f"P{i+1}" for i in range(n + 3)],
        "reais": valores + [None] * 3,
        "previsao": [None] * (n - 1) + [valores[-1]] + inputs["_prev"],
        "tendencia": [round(r["a"] + r["b"] * i, 2) for i in range(n + 3)],
    }
    out["estatisticas"] = inputs["_stats"]
    return out


# ==========================================================================
# Projeto 3 — Crew Hierárquica de Atendimento
# ==========================================================================
RESPOSTAS = {
    "Suporte Técnico": "Vamos resolver o problema técnico: reinicie o aplicativo, limpe o cache "
                       "e, se persistir, envie um print do erro.",
    "Financeiro": "Sobre a cobrança: verificamos sua fatura e o ajuste aparecerá em até 2 dias úteis.",
    "Comercial": "Obrigado pelo interesse! Preparamos uma proposta personalizada para o seu projeto.",
}


def projeto_atendimento(mensagem: str) -> dict:
    def especialista(ag, task, ctx, inputs):
        return f"[{ag.role}] {RESPOSTAS[ag.role]}"
    suporte = Agent("Suporte Técnico", "Resolver falhas", "Engenheiro de suporte.",
                    skills=["erro", "bug", "falha", "travando", "login", "senha", "lento",
                            "instalar", "aplicativo", "sistema", "app"],
                    brain=especialista)
    financeiro = Agent("Financeiro", "Resolver cobranças", "Analista financeiro.",
                       skills=["fatura", "cobrança", "boleto", "pagamento", "reembolso",
                               "valor", "cartão", "pix", "cobrado"],
                       brain=especialista)
    comercial = Agent("Comercial", "Fechar negócios", "Consultor de vendas.",
                      skills=["orçamento", "proposta", "contratar", "preço", "projeto",
                              "serviço", "site", "dashboard", "desenvolvimento"],
                      brain=especialista)
    gerente = Agent("Gerente de Atendimento", "Delegar cada chamado ao especialista certo",
                    "Coordena a equipe.", allow_delegation=True)
    t = Task("Atender o cliente: {mensagem}", "Resposta ao cliente")
    crew = Crew([suporte, financeiro, comercial], [t], Process.hierarchical, manager=gerente)
    return crew.kickoff(inputs={"mensagem": mensagem}).to_dict()

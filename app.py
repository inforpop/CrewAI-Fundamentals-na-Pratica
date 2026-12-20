"""
CrewAI Fundamentals na Prática com Projetos em Python
Dashboard Flask com duas abas: Computação Clássica e Computação Quântica.
Autor: Pedro Paulo Ribeiro — www.inforpop.com
"""
from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request

from crew import real_crewai
from crew.projetos import (projeto_analise_dados, projeto_atendimento,
                           projeto_pesquisa_redacao)
from quantum.simulador import chsh, grover_agente, qaoa_alocacao

app = Flask(__name__)

CONTATOS = {
    "site": "https://www.inforpop.com",
    "site_txt": "www.inforpop.com",
    "whatsapp": "https://wa.me/5521999618643",
    "whatsapp_txt": "55 21 99961-8643",
    "email": "inforpop@hotmail.com",
    "linkedin": "https://www.linkedin.com/in/pedro-paulo-ribeiro-pcd-1451498/",
    "linkedin_txt": "Pedro Paulo Ribeiro",
}


def _erro(msg: str, code: int = 400):
    return jsonify({"erro": msg}), code


@app.get("/")
def index():
    return render_template("index.html", c=CONTATOS, crewai_real=real_crewai.disponivel())


@app.get("/health")
def health():
    return {"status": "ok"}


# ------------------------- Computação Clássica -------------------------
@app.post("/api/classica/pesquisa")
def api_pesquisa():
    tema = (request.json or {}).get("tema", "").strip()[:120]
    if not tema:
        return _erro("Informe um tema.")
    usar_real = (request.json or {}).get("real") and real_crewai.disponivel()
    if usar_real:
        try:
            return jsonify(real_crewai.pesquisa_redacao_real(tema))
        except Exception as e:  # cai para o modo offline
            out = projeto_pesquisa_redacao(tema)
            out["log"].insert(0, f"⚠ CrewAI real falhou ({e}); usando modo offline.")
            return jsonify(out)
    return jsonify(projeto_pesquisa_redacao(tema))


@app.post("/api/classica/dados")
def api_dados():
    txt = str((request.json or {}).get("valores", ""))
    try:
        valores = [float(v) for v in txt.replace(";", ",").split(",") if v.strip()]
    except ValueError:
        return _erro("Use apenas números separados por vírgula.")
    if not 3 <= len(valores) <= 60:
        return _erro("Informe entre 3 e 60 valores.")
    return jsonify(projeto_analise_dados(valores))


@app.post("/api/classica/atendimento")
def api_atendimento():
    msg = (request.json or {}).get("mensagem", "").strip()[:500]
    if not msg:
        return _erro("Escreva a mensagem do cliente.")
    return jsonify(projeto_atendimento(msg))


# ------------------------- Computação Quântica -------------------------
@app.post("/api/quantica/qaoa")
def api_qaoa():
    d = request.json or {}
    try:
        custos = [[float(a), float(b)] for a, b in d.get("custos", [])]
        penal = float(d.get("penalidade", 1.0))
        p = int(d.get("camadas", 2))
    except (TypeError, ValueError):
        return _erro("Custos inválidos.")
    if not 2 <= len(custos) <= 8:
        return _erro("Use de 2 a 8 tarefas.")
    return jsonify(qaoa_alocacao(custos, penal, max(1, min(p, 4))))


@app.post("/api/quantica/grover")
def api_grover():
    hs = (request.json or {}).get("habilidades", [])
    if isinstance(hs, str):
        hs = hs.split(",")
    return jsonify(grover_agente(hs))


@app.post("/api/quantica/chsh")
def api_chsh():
    try:
        rodadas = int((request.json or {}).get("rodadas", 2000))
    except (TypeError, ValueError):
        return _erro("Número de rodadas inválido.")
    return jsonify(chsh(max(100, min(rodadas, 20000))))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)), debug=False)

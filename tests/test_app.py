from app import app


def cli():
    app.testing = True
    return app.test_client()


def test_index():
    r = cli().get("/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    assert "Computação Clássica" in html and "Computação Quântica" in html
    assert "wa.me/5521999618643" in html and "inforpop@hotmail.com" in html


def test_classica():
    c = cli()
    assert "CrewAI" in c.post("/api/classica/pesquisa", json={"tema": "CrewAI"}).json["raw"]
    d = c.post("/api/classica/dados", json={"valores": "1,2,3,4"}).json
    assert d["grafico"]["previsao"][-1] == 7.0
    a = c.post("/api/classica/atendimento", json={"mensagem": "fatura cobrada errada"}).json
    assert a["raw"].startswith("[Financeiro]")
    assert c.post("/api/classica/dados", json={"valores": "a,b"}).status_code == 400


def test_quantica():
    c = cli()
    q = c.post("/api/quantica/qaoa", json={"custos": [[3, 1], [1, 4], [2, 2], [5, 1]]}).json
    assert q["melhor_quantico"]["custo"] == q["otimo_classico"]["custo"]
    g = c.post("/api/quantica/grover", json={"habilidades": "python, dados"}).json
    assert g["prob_sucesso"] > 0.9
    h = c.post("/api/quantica/chsh", json={"rodadas": 3000}).json
    assert h["taxa_quantica"] > h["limite_classico"]

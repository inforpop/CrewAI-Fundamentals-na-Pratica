# 🤖 CrewAI Fundamentals na Prática com Projetos em Python

Dashboard em **Flask** com duas abas — **Computação Clássica** e **Computação Quântica** — pronto para implantação no **Heroku**.

📞 **Meus Contatos:** [www.inforpop.com](https://www.inforpop.com)
📱 WhatsApp: [55 21 99961-8643](https://wa.me/5521999618643)
✉️ Email: inforpop@hotmail.com
🔗 LinkedIn: [Pedro Paulo Ribeiro](https://www.linkedin.com/in/pedro-paulo-ribeiro-pcd-1451498/)

![Qualidade · Agilidade · Simplicidade](static/img/banner.png)

---

## Fundamentos do CrewAI cobertos

| Conceito | O que é | Onde está |
|---|---|---|
| `Agent` | papel (`role`), objetivo (`goal`), história (`backstory`), ferramentas | `crew/core.py` |
| `Task` | `description`, `expected_output`, `agent`, `context` | `crew/core.py` |
| `Crew` | equipe que executa as tarefas com `kickoff(inputs=...)` | `crew/core.py` |
| `Process` | `sequential` ou `hierarchical` (com gerente que delega) | `crew/core.py` |
| `Tools` | funções Python expostas ao agente com `@tool` | `crew/projetos.py` |

O núcleo `crew/core.py` reproduz a API do CrewAI e roda **offline, sem chave de API** — o dashboard funciona no Heroku sem custo de LLM.
O arquivo `crew/real_crewai.py` mostra o mesmo projeto com o **pacote oficial `crewai`** e um LLM real (opcional).

## 💻 Aba Computação Clássica

1. **Crew de Pesquisa e Redação** — Pesquisador → Redator → Editor (processo sequencial, ferramenta `base_de_conhecimento`).
2. **Crew de Análise de Dados** — Analista (ferramentas `estatisticas` e `regressao_linear`) → Previsor → Relator, com gráfico real × previsão × tendência.
3. **Crew Hierárquica de Atendimento** — um gerente delega o chamado ao Suporte Técnico, Financeiro ou Comercial.

## ⚛️ Aba Computação Quântica

Simulador de vetor de estado em NumPy (sem bibliotecas pesadas):

1. **QAOA** — divide tarefas entre dois agentes minimizando esforço + desequilíbrio de carga; compara com o ótimo clássico por força bruta.
2. **Grover** — encontra, entre 16 agentes (4 qubits), quem tem todas as habilidades pedidas, em ≈√N consultas.
3. **Jogo CHSH** — dois agentes emaranhados (par de Bell) vencem ≈85% das rodadas contra o limite clássico de 75%.

## Estrutura

```
crewai-fundamentals/
├── app.py                  # rotas Flask e API JSON
├── crew/
│   ├── core.py             # Agent, Task, Crew, Process, Tool
│   ├── projetos.py         # 3 projetos clássicos
│   └── real_crewai.py      # versão com o pacote crewai (opcional)
├── quantum/simulador.py    # QAOA, Grover, CHSH
├── templates/index.html    # dashboard com as duas abas
├── static/                 # css, js (Chart.js local) e banner
├── tests/test_app.py
├── Procfile  requirements.txt  requirements-crewai.txt  .python-version
```

## Executar localmente

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                    # http://localhost:5000
pytest -q                        # testes (pip install pytest)
```

## Implantar no Heroku

```bash
git init
git add .
git commit -m "CrewAI Fundamentals na Prática"
heroku login
heroku create crewai-fundamentals-inforpop
git push heroku main             # ou: git push heroku master
heroku open
```

O `Procfile` inicia com `gunicorn app:app` e o `.python-version` fixa o Python 3.12.

### (Opcional) Usar o CrewAI real com LLM

```bash
# no requirements.txt, acrescente a linha: crewai
heroku config:set CREWAI_LLM="openai/gpt-4o-mini" OPENAI_API_KEY="sua-chave"
# ou: CREWAI_LLM="anthropic/<modelo>" ANTHROPIC_API_KEY="sua-chave"
```

Com o pacote e a chave configurados, aparece a opção **"usar LLM real"** no projeto 1. Sem isso, tudo roda no núcleo offline.

---
© Pedro Paulo Ribeiro · Qualidade · Agilidade · Simplicidade

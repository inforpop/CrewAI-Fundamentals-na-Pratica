"""
Aba Computação Quântica — simulador de vetor de estado em NumPy
(sem dependências pesadas, roda no Heroku).

1. QAOA: alocação de tarefas entre dois agentes de uma crew
2. Grover: busca do agente com as habilidades exigidas
3. Jogo CHSH: dois agentes coordenados por emaranhamento (Bell)
"""
from __future__ import annotations

import itertools
import math

import numpy as np

H = np.array([[1, 1], [1, -1]]) / math.sqrt(2)


# --------------------------------------------------------------------------
# utilidades do simulador
# --------------------------------------------------------------------------
def apply_1q(state: np.ndarray, gate: np.ndarray, q: int, n: int) -> np.ndarray:
    """Aplica porta de 1 qubit no qubit q (qubit 0 = bit menos significativo)."""
    psi = state.reshape([2] * n)
    axis = n - 1 - q
    psi = np.moveaxis(psi, axis, 0)
    psi = np.tensordot(gate, psi, axes=([1], [0]))
    return np.moveaxis(psi, 0, axis).reshape(-1)


def rx(theta: float) -> np.ndarray:
    c, s = math.cos(theta / 2), math.sin(theta / 2)
    return np.array([[c, -1j * s], [-1j * s, c]])


def bits(i: int, n: int) -> str:
    """Bitstring com a tarefa 1 à esquerda."""
    return "".join(str((i >> q) & 1) for q in range(n))


# ==========================================================================
# 1) QAOA — alocação de tarefas
# ==========================================================================
def custo_alocacao(x: int, custos: np.ndarray, penal: float) -> float:
    n = custos.shape[0]
    total, carga1 = 0.0, 0
    for t in range(n):
        a = (x >> t) & 1
        total += custos[t, a]
        carga1 += a
    carga0 = n - carga1
    return total + penal * (carga0 - carga1) ** 2


def qaoa_alocacao(custos: list[list[float]], penal: float = 1.0, p: int = 2,
                  grade: int = 16, seed: int = 7) -> dict:
    C = np.asarray(custos, dtype=float)
    n = C.shape[0]
    N = 2 ** n
    diag = np.array([custo_alocacao(x, C, penal) for x in range(N)])
    # normaliza para a escala de ângulos ficar estável
    dn = (diag - diag.min()) / (np.ptp(diag) or 1.0)

    def estado(gammas, betas):
        psi = np.full(N, 1 / math.sqrt(N), dtype=complex)
        for g, b in zip(gammas, betas):
            psi = psi * np.exp(-1j * g * dn)          # operador de custo
            mixer = rx(2 * b)
            for q in range(n):                         # operador misturador
                psi = apply_1q(psi, mixer, q, n)
        return psi

    def energia(gammas, betas):
        pr = np.abs(estado(gammas, betas)) ** 2
        return float(pr @ diag)

    # busca em grade para p=1, depois refinamento aleatório para p camadas
    gs = np.linspace(0, 2 * math.pi, grade)
    bs = np.linspace(0, math.pi, grade)
    best = min(((energia([g], [b]), g, b) for g in gs for b in bs))
    gammas, betas = [best[1]] * p, [best[2]] * p
    e_best = energia(gammas, betas)
    rng = np.random.default_rng(seed)
    passo = 0.4
    for _ in range(300):
        g2 = [g + rng.normal(0, passo) for g in gammas]
        b2 = [b + rng.normal(0, passo) for b in betas]
        e2 = energia(g2, b2)
        if e2 < e_best:
            gammas, betas, e_best = g2, b2, e2
        passo *= 0.99
    probs = np.abs(estado(gammas, betas)) ** 2
    ordem = np.argsort(-probs)
    x_q = int(ordem[0])
    x_c = int(np.argmin(diag))  # ótimo por força bruta (referência clássica)
    top = [{"alocacao": bits(int(i), n), "prob": round(float(probs[i]), 4),
            "custo": round(float(diag[i]), 3)} for i in ordem[:8]]
    return {
        "n_qubits": n,
        "gammas": [round(g, 4) for g in gammas],
        "betas": [round(b, 4) for b in betas],
        "energia_esperada": round(e_best, 4),
        "media_aleatoria": round(float(diag.mean()), 4),
        "melhor_quantico": {"alocacao": bits(x_q, n), "custo": round(float(diag[x_q]), 3),
                            "prob": round(float(probs[x_q]), 4)},
        "otimo_classico": {"alocacao": bits(x_c, n), "custo": round(float(diag[x_c]), 3)},
        "prob_otimo": round(float(probs[diag == diag.min()].sum()), 4),
        "top": top,
    }


# ==========================================================================
# 2) Grover — busca do agente certo
# ==========================================================================
AGENTES = [
    ("Pesquisador", {"pesquisa", "python"}),
    ("Redator", {"escrita"}),
    ("Analista", {"python", "dados"}),
    ("Engenheiro", {"python", "nuvem"}),
    ("Designer", {"web"}),
    ("Cientista Quântico", {"python", "quantica"}),
    ("Revisor", {"escrita", "pesquisa"}),
    ("DevOps", {"nuvem", "web"}),
    ("Estatístico", {"dados"}),
    ("Gerente", {"gestao"}),
    ("Professor", {"escrita", "dados"}),
    ("Full Stack", {"python", "web"}),
    ("Arquiteto", {"nuvem", "dados"}),
    ("Pesquisador Quântico", {"pesquisa", "quantica"}),
    ("Comercial", {"gestao", "escrita"}),
    ("Cientista de Dados", {"python", "dados", "nuvem"}),
]


def grover_agente(habilidades: list[str]) -> dict:
    req = {h.strip().lower() for h in habilidades if h.strip()}
    n = 4
    N = 2 ** n
    marcados = [i for i, (_, hs) in enumerate(AGENTES) if req and req <= hs]
    M = len(marcados)
    if M == 0:
        return {"erro": "Nenhum agente possui todas as habilidades pedidas.",
                "agentes": [{"nome": a, "habilidades": sorted(h)} for a, h in AGENTES]}
    k = max(1, int(math.floor(math.pi / 4 * math.sqrt(N / M))))
    psi = np.full(N, 1 / math.sqrt(N), dtype=complex)
    historico = [np.abs(psi) ** 2]
    oracle = np.ones(N)
    oracle[marcados] = -1
    for _ in range(k):
        psi = psi * oracle                       # oráculo: inverte a fase
        psi = 2 * psi.mean() - psi               # difusão: inversão em torno da média
        historico.append(np.abs(psi) ** 2)
    final = historico[-1]
    return {
        "habilidades": sorted(req),
        "marcados": [AGENTES[i][0] for i in marcados],
        "iteracoes": k,
        "consultas_classicas_media": round((N + 1) / (M + 1), 2),
        "prob_sucesso": round(float(final[marcados].sum()), 4),
        "labels": [a for a, _ in AGENTES],
        "probs_final": [round(float(x), 4) for x in final],
        "evolucao": [round(float(h[marcados].sum()), 4) for h in historico],
    }


# ==========================================================================
# 3) Jogo CHSH — coordenação por emaranhamento
# ==========================================================================
def _medir_par(theta_a: float, theta_b: float) -> np.ndarray:
    """Probabilidades de (a,b) ao medir |Φ+> nas bases rotacionadas."""
    bell = np.array([1, 0, 0, 1]) / math.sqrt(2)

    def base(t):
        return np.array([[math.cos(t), math.sin(t)], [-math.sin(t), math.cos(t)]])
    U = np.kron(base(theta_a), base(theta_b))
    return np.abs(U @ bell) ** 2  # ordem: 00, 01, 10, 11


def chsh(rodadas: int = 2000, seed: int = 42) -> dict:
    rng = np.random.default_rng(seed)
    ang_a = [0.0, math.pi / 4]
    ang_b = [math.pi / 8, -math.pi / 8]
    vit_q = 0
    for _ in range(rodadas):
        x, y = rng.integers(0, 2, size=2)
        pr = _medir_par(ang_a[x], ang_b[y])
        r = rng.choice(4, p=pr / pr.sum())
        a, b = r >> 1, r & 1
        vit_q += int((a ^ b) == (x & y))
    # melhor estratégia clássica determinística (força bruta)
    melhor_c = 0.0
    for fa in itertools.product([0, 1], repeat=2):
        for fb in itertools.product([0, 1], repeat=2):
            v = sum(((fa[x] ^ fb[y]) == (x & y)) for x in (0, 1) for y in (0, 1)) / 4
            melhor_c = max(melhor_c, v)
    teorico = math.cos(math.pi / 8) ** 2
    return {
        "rodadas": rodadas,
        "taxa_quantica": round(vit_q / rodadas, 4),
        "teorico_quantico": round(teorico, 4),
        "limite_classico": melhor_c,
        "S_chsh": round(2 * math.sqrt(2), 4),
    }

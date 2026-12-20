// Abas
document.querySelectorAll(".aba").forEach(b => b.addEventListener("click", () => {
  document.querySelectorAll(".aba").forEach(x => x.classList.remove("ativa"));
  document.querySelectorAll(".painel").forEach(x => x.classList.remove("ativo"));
  b.classList.add("ativa");
  document.getElementById(b.dataset.alvo).classList.add("ativo");
}));

const graficos = {};
const esc = s => String(s).replace(/[&<>]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c]));
const $ = id => document.getElementById(id);

async function post(url, body, alvo) {
  $(alvo).innerHTML = "⏳ executando...";
  try {
    const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json"},
                                body: JSON.stringify(body)});
    const d = await r.json();
    if (!r.ok || d.erro) { $(alvo).innerHTML = `<span class="erro">${esc(d.erro || "Erro")}</span>`; return null; }
    return d;
  } catch (e) { $(alvo).innerHTML = `<span class="erro">${esc(e)}</span>`; return null; }
}

function grafico(id, cfg) {
  if (typeof Chart === "undefined") return;
  if (graficos[id]) graficos[id].destroy();
  Chart.defaults.color = "#9fb0cc";
  graficos[id] = new Chart($(id), cfg);
}

function crewHTML(d) {
  const tarefas = (d.tasks_output || []).map((t, i) =>
    `<div class="kpi"><b>${i + 1}. ${esc(t.agent)}</b>${esc(t.description).slice(0, 60)}</div>`).join("");
  return `<div class="log">${d.log.map(esc).join("\n")}</div>
          <div class="kpis">${tarefas}</div>
          <div class="final">${esc(d.raw)}</div>`;
}

const kpis = arr => `<div class="kpis">${arr.map(([k, v]) => `<div class="kpi"><b>${esc(v)}</b>${esc(k)}</div>`).join("")}</div>`;

// ---------------- Clássica ----------------
async function pesquisa() {
  const d = await post("/api/classica/pesquisa",
    {tema: $("tema").value, real: $("real") ? $("real").checked : false}, "r-pesquisa");
  if (d) $("r-pesquisa").innerHTML = crewHTML(d);
}

async function dados() {
  const d = await post("/api/classica/dados", {valores: $("valores").value}, "r-dados");
  if (!d) return;
  const e = d.estatisticas;
  $("r-dados").innerHTML = kpis([["média", e.media], ["mediana", e.mediana], ["desvio", e.desvio],
                                  ["mín", e.minimo], ["máx", e.maximo]]) + crewHTML(d);
  const g = d.grafico;
  grafico("g-dados", {type: "line", data: {labels: g.labels, datasets: [
    {label: "Real", data: g.reais, borderColor: "#9bd33a", tension: .25},
    {label: "Previsão", data: g.previsao, borderColor: "#f2b632", borderDash: [6, 4]},
    {label: "Tendência", data: g.tendencia, borderColor: "#3d8bfd", pointRadius: 0, borderWidth: 1}]}});
}

async function atendimento() {
  const d = await post("/api/classica/atendimento", {mensagem: $("msg").value}, "r-atendimento");
  if (d) $("r-atendimento").innerHTML = crewHTML(d);
}

// ---------------- Quântica ----------------
async function qaoa() {
  const custos = $("custos").value.split("\n").filter(l => l.trim())
    .map(l => l.split(/[:;,]/).map(Number));
  const d = await post("/api/quantica/qaoa",
    {custos, penalidade: +$("penal").value, camadas: +$("camadas").value}, "r-qaoa");
  if (!d) return;
  const q = d.melhor_quantico, c = d.otimo_classico;
  const leg = s => s.split("").map((b, i) => `T${i + 1}→${b === "0" ? "A" : "B"}`).join("  ");
  $("r-qaoa").innerHTML = kpis([["qubits", d.n_qubits], ["P(ótimo)", (d.prob_otimo * 100).toFixed(1) + "%"],
      ["custo médio QAOA", d.energia_esperada], ["custo médio aleatório", d.media_aleatoria]]) +
    `<div class="final">⚛ Mais provável: ${q.alocacao} (custo ${q.custo})\n   ${leg(q.alocacao)}\n` +
    `💻 Ótimo clássico (força bruta): ${c.alocacao} (custo ${c.custo})\n` +
    `γ = [${d.gammas}]\nβ = [${d.betas}]</div>`;
  grafico("g-qaoa", {type: "bar", data: {labels: d.top.map(t => t.alocacao),
    datasets: [{label: "Probabilidade", data: d.top.map(t => t.prob), backgroundColor: "#a06bff"}]}});
}

async function grover() {
  const d = await post("/api/quantica/grover", {habilidades: $("habs").value}, "r-grover");
  if (!d) return;
  $("r-grover").innerHTML = kpis([["iterações", d.iteracoes], ["P(sucesso)", (d.prob_sucesso * 100).toFixed(1) + "%"],
      ["consultas clássicas (média)", d.consultas_classicas_media]]) +
    `<div class="final">Agentes encontrados: ${d.marcados.map(esc).join(", ")}\n` +
    `Evolução de P(sucesso): ${d.evolucao.map(x => (x * 100).toFixed(1) + "%").join(" → ")}</div>`;
  grafico("g-grover", {type: "bar", data: {labels: d.labels, datasets: [{label: "Probabilidade final",
    data: d.probs_final, backgroundColor: d.labels.map(l => d.marcados.includes(l) ? "#f2b632" : "#3d8bfd")}]},
    options: {scales: {x: {ticks: {autoSkip: false, maxRotation: 70, font: {size: 9}}}}}});
}

async function jogo() {
  const d = await post("/api/quantica/chsh", {rodadas: +$("rodadas").value}, "r-chsh");
  if (!d) return;
  $("r-chsh").innerHTML = kpis([["vitórias quânticas", (d.taxa_quantica * 100).toFixed(1) + "%"],
      ["teórico cos²(π/8)", (d.teorico_quantico * 100).toFixed(1) + "%"],
      ["limite clássico", (d.limite_classico * 100).toFixed(0) + "%"], ["S de Tsirelson", d.S_chsh]]) +
    `<div class="final">Em ${d.rodadas} rodadas, os agentes que compartilham um par de Bell ` +
    `superaram a melhor estratégia clássica possível.</div>`;
  grafico("g-chsh", {type: "bar", data: {labels: ["Clássico (máx.)", "Quântico (simulado)", "Quântico (teórico)"],
    datasets: [{label: "Taxa de vitória", data: [d.limite_classico, d.taxa_quantica, d.teorico_quantico],
      backgroundColor: ["#9bd33a", "#a06bff", "#3d8bfd"]}]}, options: {scales: {y: {min: 0, max: 1}}}});
}

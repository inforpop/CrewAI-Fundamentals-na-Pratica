"""
Núcleo didático que reproduz os fundamentos do CrewAI:
Agent, Task, Crew, Process (sequential / hierarchical) e Tools.

A API espelha a do pacote `crewai` (role, goal, backstory, description,
expected_output, context, kickoff(inputs=...)), mas roda 100% offline,
sem chave de API, com um "LLM" determinístico baseado em regras.
Assim o dashboard funciona no Heroku sem custo. Para usar o CrewAI real,
veja crew/real_crewai.py.
"""
from __future__ import annotations

import re
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


# --------------------------------------------------------------------------
# Ferramentas (equivalente ao decorador @tool do CrewAI)
# --------------------------------------------------------------------------
@dataclass
class Tool:
    name: str
    description: str
    func: Callable[..., Any]

    def run(self, *args, **kwargs) -> Any:
        return self.func(*args, **kwargs)


def tool(name: str):
    """Decorador: transforma uma função Python numa ferramenta de agente."""
    def wrapper(func: Callable[..., Any]) -> Tool:
        return Tool(name=name, description=(func.__doc__ or "").strip(), func=func)
    return wrapper


# --------------------------------------------------------------------------
# Agente
# --------------------------------------------------------------------------
@dataclass
class Agent:
    role: str
    goal: str
    backstory: str
    tools: list[Tool] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)
    allow_delegation: bool = False
    verbose: bool = True
    # "cérebro" do agente: recebe (agente, tarefa, contexto, inputs) e devolve texto
    brain: Callable[["Agent", "Task", str, dict], str] | None = None

    def execute(self, task: "Task", context: str, inputs: dict) -> str:
        if self.brain is None:
            return f"[{self.role}] concluiu: {task.render(inputs)}"
        return self.brain(self, task, context, inputs)

    def use_tool(self, name: str, *args, **kwargs) -> Any:
        for t in self.tools:
            if t.name == name:
                return t.run(*args, **kwargs)
        raise KeyError(f"O agente '{self.role}' não possui a ferramenta '{name}'.")


# --------------------------------------------------------------------------
# Tarefa
# --------------------------------------------------------------------------
@dataclass
class Task:
    description: str
    expected_output: str
    agent: Agent | None = None
    context: list["Task"] = field(default_factory=list)
    output: "TaskOutput | None" = None

    def render(self, inputs: dict) -> str:
        """Substitui {variaveis} como no kickoff(inputs=...) do CrewAI."""
        def rep(m: re.Match) -> str:
            return str(inputs.get(m.group(1), m.group(0)))
        return re.sub(r"\{(\w+)\}", rep, self.description)


@dataclass
class TaskOutput:
    description: str
    agent: str
    raw: str
    seconds: float


@dataclass
class CrewOutput:
    raw: str
    tasks_output: list[TaskOutput]
    log: list[str]

    def to_dict(self) -> dict:
        return {
            "raw": self.raw,
            "log": self.log,
            "tasks_output": [t.__dict__ for t in self.tasks_output],
        }


class Process(str, Enum):
    sequential = "sequential"
    hierarchical = "hierarchical"


# --------------------------------------------------------------------------
# Crew (a equipe)
# --------------------------------------------------------------------------
@dataclass
class Crew:
    agents: list[Agent]
    tasks: list[Task]
    process: Process = Process.sequential
    manager: Agent | None = None
    verbose: bool = True

    def _pick_agent(self, task: Task, inputs: dict, log: list[str]) -> Agent:
        """No processo hierárquico o gerente escolhe o agente pela
        sobreposição entre as palavras da tarefa e as habilidades."""
        words = set(re.findall(r"\w+", task.render(inputs).lower()))
        best, best_score = self.agents[0], -1
        for ag in self.agents:
            score = sum(1 for s in ag.skills if s.lower() in words)
            if score > best_score:
                best, best_score = ag, score
        mgr = self.manager.role if self.manager else "Gerente"
        log.append(f"🧭 {mgr} delegou a tarefa para '{best.role}' (pontuação {best_score}).")
        return best

    def kickoff(self, inputs: dict | None = None) -> CrewOutput:
        inputs = inputs or {}
        log: list[str] = [f"🚀 Crew iniciada — processo {self.process.value}, "
                          f"{len(self.agents)} agentes, {len(self.tasks)} tarefas."]
        outputs: list[TaskOutput] = []
        previous = ""
        for i, task in enumerate(self.tasks, 1):
            if self.process == Process.hierarchical:
                agent = self._pick_agent(task, inputs, log)
            else:
                agent = task.agent or self.agents[(i - 1) % len(self.agents)]
            ctx_parts = [t.output.raw for t in task.context if t.output]
            context = "\n".join(ctx_parts) if ctx_parts else previous
            log.append(f"▶️ Tarefa {i} → {agent.role}: {task.render(inputs)[:90]}")
            t0 = time.perf_counter()
            raw = agent.execute(task, context, inputs)
            dt = time.perf_counter() - t0
            task.output = TaskOutput(task.render(inputs), agent.role, raw, round(dt, 4))
            outputs.append(task.output)
            previous = raw
            log.append(f"✅ Tarefa {i} concluída por {agent.role} em {dt*1000:.1f} ms.")
        log.append("🏁 Crew finalizada.")
        return CrewOutput(raw=previous, tasks_output=outputs, log=log)

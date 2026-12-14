"""Оркестрація: цикл Observe -> Reason -> Validate -> Act -> Update -> Evaluate."""

import time
from collections.abc import Callable

from .environment import list_status_class, lookup_http_status
from .errors import DecisionError
from .reasoning import get_decision
from .state import AgentState
from .validator import validate_decision

# Три різні обмеження (п.18):
# MAX_STEPS     - скільки ітерацій циклу; захищає від зациклення.
#                 6 = до 3 пошуків (запит типу C) + finish + 2 спроби виправити
#                 відхилене рішення.
# MAX_ACTIONS   - скільки дій над середовищем (finish і відхилені рішення
#                 не рахуються); обмежує вплив агента на зовнішній світ.
#                 4 = 3 пошуки + 1 запас (наприклад, list_status_class).
# MAX_LLM_CALLS - скільки звернень до моделі; обмежує вартість і квоту API.
#                 Зараз один крок = один виклик LLM, тому числа збігаються з
#                 MAX_STEPS; ліміт стане окремим, щойно на кроці з'являться
#                 повторні запити (ретраї, самоперевірка).
MAX_STEPS = 6
MAX_ACTIONS = 4
MAX_LLM_CALLS = 6

# Дії, що звертаються до середовища (на них діє MAX_ACTIONS)
TOOLS: dict[str, Callable[[dict], str]] = {
    "lookup_http_status": lambda args: lookup_http_status(args["code"]),
    "list_status_class": lambda args: list_status_class(args["status_class"]),
}

# Функцію рішень передають параметром: у тестах її замінює сценарій без LLM
DecideFn = Callable[[str, list[str], int, int], dict]


def execute_action(decision: dict, state: AgentState, max_actions: int) -> str | None:
    """Dispatcher: перетворює перевірене рішення на виклик Python-функції."""
    action = decision["action"]
    args = decision["arguments"]
    if action == "finish":
        state.final_answer = args["answer"]
        state.finished = True
        state.stop_reason = "finish"
        return None
    if action in TOOLS:
        if state.actions >= max_actions:
            return (f"LIMIT: action budget ({max_actions}) is exhausted; "
                    "call finish with the facts you already have.")
        state.actions += 1
        return TOOLS[action](args)
    raise DecisionError(f"no handler for action {action!r}")


def print_step(record: dict) -> None:
    print(f"\nSTEP {record['step']}")
    print(f"  ACTION: {record['action']} {record['arguments'] or ''}")
    if record.get("decision_summary"):
        print(f"  DECISION: {record['decision_summary']}")
    if record["observation"] is not None:
        print(f"  OBSERVATION: {record['observation']}")


def stop(state: AgentState, reason: str, limit: int) -> None:
    state.finished = True
    state.stop_reason = reason
    state.final_answer = (
        f"Агент зупинився: вичерпано ліміт {reason} ({limit}) "
        "без фінальної відповіді."
    )


def run_agent(goal: str, decide: DecideFn = get_decision,
              max_steps: int = MAX_STEPS, max_actions: int = MAX_ACTIONS,
              max_llm_calls: int = MAX_LLM_CALLS) -> AgentState:
    state = AgentState(goal=goal)
    while not state.finished:
        # EVALUATE (бюджет): ліміти перевіряють до нового виклику LLM
        if state.step >= max_steps:
            stop(state, "max_steps", max_steps)
            break
        if state.llm_calls >= max_llm_calls:
            stop(state, "max_llm_calls", max_llm_calls)
            break

        state.step += 1
        record: dict = {"step": state.step}
        decision: dict | None = None
        started = time.perf_counter()
        try:
            state.llm_calls += 1                                    # OBSERVE + REASON
            decision = decide(state.goal, state.observations, state.step, max_steps)
            validate_decision(decision)                             # VALIDATE
            observation = execute_action(decision, state, max_actions)  # ACT
            record.update(action=decision["action"],
                          arguments=decision["arguments"],
                          decision_summary=decision.get("decision_summary", ""))
        except DecisionError as exc:
            # Помилка стає спостереженням, і модель отримує шанс виправитися
            observation = f"ERROR: {exc}"
            record.update(action="rejected", arguments=None,
                          decision_summary="", rejected=decision)

        record["observation"] = observation
        record["seconds"] = round(time.perf_counter() - started, 2)
        state.trace.append(record)
        if observation is not None:
            state.observations.append(observation)                  # UPDATE STATE
        print_step(record)
    return state

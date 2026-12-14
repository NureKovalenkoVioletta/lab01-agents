"""Тести циклу без звернень до API: рішення моделі підміняє сценарій."""

from agent.loop import run_agent


def scripted(decisions):
    queue = iter(decisions)

    def decide(goal, observations, step, max_steps):
        return next(queue)

    return decide


def test_lookup_then_finish():
    decide = scripted([
        {"action": "lookup_http_status", "arguments": {"code": "404"},
         "decision_summary": "Потрібні дані про 404."},
        {"action": "finish", "arguments": {"answer": "404 - ресурс не знайдено."},
         "decision_summary": "Даних достатньо."},
    ])
    state = run_agent("Що означає 404?", decide=decide)
    assert state.stop_reason == "finish"
    assert state.llm_calls == 2
    assert state.observations[0].startswith("404:")


def test_stops_at_max_steps():
    def endless(goal, observations, step, max_steps):
        return {"action": "lookup_http_status", "arguments": {"code": "200"}}

    state = run_agent("Зациклитися", decide=endless, max_steps=3)
    assert state.stop_reason == "max_steps"
    assert state.step == 3


def test_invalid_action_becomes_observation():
    decide = scripted([
        {"action": "rm_rf", "arguments": {}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Тест", decide=decide)
    assert state.observations[0].startswith("ERROR: unknown action")
    assert state.stop_reason == "finish"


def test_class_then_lookup_then_finish():
    """П.17: запит, для якого потрібні обидві дії."""
    decide = scripted([
        {"action": "list_status_class", "arguments": {"status_class": "4xx"}},
        {"action": "lookup_http_status", "arguments": {"code": "401"}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Які коди 4xx є і що таке 401?", decide=decide)
    assert state.observations[0].startswith("4xx")
    assert state.observations[1].startswith("401:")
    assert state.actions == 2
    assert state.stop_reason == "finish"


def test_stops_at_max_llm_calls():
    """П.18: бюджет викликів LLM спрацьовує раніше за MAX_STEPS."""
    def endless(goal, observations, step, max_steps):
        return {"action": "lookup_http_status", "arguments": {"code": "200"}}

    state = run_agent("Зациклитися", decide=endless, max_steps=6, max_llm_calls=2)
    assert state.stop_reason == "max_llm_calls"
    assert state.llm_calls == 2


def test_action_budget_blocks_extra_actions():
    """П.18: після MAX_ACTIONS дія не виконується, модель отримує LIMIT."""
    decide = scripted([
        {"action": "lookup_http_status", "arguments": {"code": "200"}},
        {"action": "lookup_http_status", "arguments": {"code": "201"}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Тест", decide=decide, max_actions=1)
    assert state.actions == 1
    assert state.observations[1].startswith("LIMIT")
    assert state.stop_reason == "finish"

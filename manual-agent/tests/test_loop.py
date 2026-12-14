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

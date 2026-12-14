# lab01-agents

Лабораторна робота № 1 з дисципліни «Штучний інтелект у програмній інженерії»:
власний цикл агента Observe → Reason → Validate → Act → Update → Evaluate
і той самий агент на Google ADK.

- **Варіант 7: коди стану HTTP.**
- **Автор:** Коваленко Віолетта Олександрівна, група ПЗПІ-23-3, ХНУРЕ.
- **Паспорт агента:** [AGENT-CARD.md](AGENT-CARD.md).

## Структура

| Шлях | Що це |
|---|---|
| `manual-agent/` | Власний агент без фреймворку |
| `manual-agent/agent/environment.py` | Середовище: 10 кодів стану з RFC 9110, дії `lookup_http_status` і `list_status_class` |
| `manual-agent/agent/state.py` | `AgentState`: мета, спостереження, трасування, лічильники |
| `manual-agent/agent/reasoning.py` | Компонент рішень на Gemini API, JSON-контракт `{action, arguments, decision_summary}` |
| `manual-agent/agent/validator.py` | Білий список дій і перевірка аргументів |
| `manual-agent/agent/loop.py` | Диспетчер і цикл агента з лімітами `MAX_STEPS`, `MAX_ACTIONS`, `MAX_LLM_CALLS` |
| `manual-agent/baseline.py` | Базова лінія: один виклик LLM без циклу |
| `manual-agent/main.py` | Запуск, режими `agent` / `oneshot`, запис `traces/*.json` |
| `manual-agent/tests/` | Тести середовища, валідатора і циклу (без звернень до API) |
| `manual-agent/traces/` | Трасування запусків |
| `adk-agent/` | Той самий агент на Google ADK (шаблон `agents-cli create --prototype`) |
| `adk-agent/app/agent.py` | Інструкція агента та реєстрація інструментів |
| `adk-agent/app/environment.py` | Копія середовища з `manual-agent` |

## Запуск

Потрібні WSL 2 / Linux, `uv`, Python 3.12 і ключ Gemini API.

У кожному проєкті створіть `.env` за зразком `.env.example` і вкажіть у ньому ключ.
Файл `.env` у Git не потрапляє.

```bash
# власний агент
cd manual-agent
uv sync
uv run python main.py "Коли повертати 400, 401 чи 403?"
uv run python main.py "Коли повертати 400, 401 чи 403?" --mode oneshot
uv run python main.py "Що таке 404?" --max-steps 4
uv run pytest -v

# ADK-агент
cd ../adk-agent
agents-cli install
agents-cli playground
agents-cli run "Порівняй 401 і 403"
agents-cli lint
uv run --env-file .env pytest tests/unit tests/integration
```

## Модель

У МВ використано `gemini-3.8-flash`. 14.12.2026 вона тривало повертала
`503 UNAVAILABLE`, тому для всіх трьох систем експерименту обрано `gemini-3.7-flash`.
Деталі наведено у звіті.

## Ліцензія

MIT, див. [LICENSE](LICENSE).

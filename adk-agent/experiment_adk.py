"""Прогін запитів експерименту на ADK-агенті (ЛР 1, п.15).

Кожен запит виконується в новій сесії InMemoryRunner, тобто без історії
попередніх запитів. Скрипт рахує виклики LLM (події з role="model"),
виклики інструментів і час, а відповідь зберігає в ../experiment/<тип>_adk.txt.

Запуск усіх запитів: uv run --env-file .env python experiment_adk.py
Один власний запит:  uv run --env-file .env python experiment_adk.py F "текст"
"""

import asyncio
import sys
import time
from pathlib import Path

from google.adk.runners import InMemoryRunner
from google.genai import types

from app.agent import MODEL, root_agent

QUERIES = {
    "A": "Що означає код стану 201?",
    "B": "Порівняй коди 301 і 304",
    "C": "Коли повертати 400, 401 чи 403?",
    "D": "Опиши код стану 429",
    "E": "Що таке код стану HTTP і навіщо сервер його повертає?",
}
OUT_DIR = Path(__file__).resolve().parent.parent / "experiment"
USER_ID = "student"
PAUSE_SECONDS = 10  # ліміт безкоштовного рівня: 15 запитів на хвилину


async def run_query(runner: InMemoryRunner, qid: str, text: str) -> None:
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id=USER_ID
    )
    message = types.Content(role="user", parts=[types.Part(text=text)])
    llm_calls = 0
    tool_calls: list[str] = []
    answer = ""
    started = time.perf_counter()
    async for event in runner.run_async(
        user_id=USER_ID, session_id=session.id, new_message=message
    ):
        content = event.content
        if content is None or content.role != "model":
            continue  # результати інструментів (role="user") не є викликами LLM
        llm_calls += 1
        for call in event.get_function_calls():
            tool_calls.append(f"{call.name}({dict(call.args or {})})")
        if event.is_final_response():
            answer = "".join(part.text or "" for part in content.parts or [])
    seconds = time.perf_counter() - started

    report = (
        f"QUERY {qid}: {text}\n\n"
        f"TOOL CALLS: {', '.join(tool_calls) or '-'}\n\n"
        f"FINAL ANSWER:\n{answer}\n\n"
        f"[adk] model: {MODEL}, LLM calls: {llm_calls}, "
        f"actions: {len(tool_calls)}, time: {seconds:.2f} s\n"
    )
    print(report)
    (OUT_DIR / f"{qid}_adk.txt").write_text(report, encoding="utf-8")


async def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    runner = InMemoryRunner(agent=root_agent, app_name="app")
    queries = {sys.argv[1]: sys.argv[2]} if len(sys.argv) == 3 else QUERIES
    for index, (qid, text) in enumerate(queries.items()):
        if index:
            await asyncio.sleep(PAUSE_SECONDS)
        await run_query(runner, qid, text)


if __name__ == "__main__":
    asyncio.run(main())

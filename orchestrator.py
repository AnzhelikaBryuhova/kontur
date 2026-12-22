"""Мультиагентный оркестратор для подготовки сайта «Контур»."""
from __future__ import annotations
import json, os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")
AGENTS = {
    "ux_analyst": "Ты UX-аналитик сайта «Контур». Оцени сценарии, навигацию, доступность, мобильную версию и форму заявки. Предложи конкретные улучшения.",
    "content_editor": "Ты редактор сайта «Контур». Оцени тексты первого экрана, услуг, подхода, портфолио и контактов. Предложи точечные улучшения ясности и тона."
}

def call_openrouter(api_key: str, role: str, prompt: str) -> tuple[str, str]:
    body = {"model": MODEL, "messages": [
        {"role": "system", "content": f"Ты работаешь как {role}. Отвечай на русском."},
        {"role": "user", "content": prompt}], "temperature": 0.5, "max_tokens": 1200}
    req = Request("https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json",
                 "HTTP-Referer": "http://localhost", "X-Title": "Kontur educational project"},
        method="POST")
    with urlopen(req, timeout=90) as response:
        data = json.loads(response.read().decode("utf-8"))
    answer = data["choices"][0]["message"]["content"]
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError(f"Агент {role} вернул пустой ответ.")
    return data.get("model", MODEL), answer.strip()

def run_orchestration(api_key: str, agent=call_openrouter) -> Path:
    REPORTS.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {name: pool.submit(agent, api_key, name, prompt)
                   for name, prompt in AGENTS.items()}
        results = {name: future.result() for name, future in futures.items()}
    experts = "\\n\\n".join(f"## {name} — {model}\\n\\n{answer}"
        for name, (model, answer) in results.items())
    lead_prompt = ("Ты ведущий разработчик. Объедини результаты в приоритизированный план улучшения сайта «Контур».\\n\\n" + experts)
    lead_model, lead_answer = agent(api_key, "lead_developer", lead_prompt)
    qa_prompt = "Ты QA-инженер. Составь чек-лист ручного и функционального тестирования по плану ниже.\\n\\n" + lead_answer
    qa_model, qa_answer = agent(api_key, "qa_tester", qa_prompt)
    report = (f"# Отчёт мультиагентного оркестратора — Контур\\n\\nДата: {datetime.now().isoformat(timespec='seconds')}\\n\\nМаршрутизатор: `{MODEL}`\\n\\n"
        + experts + f"\\n\\n## Ведущий разработчик — {lead_model}\\n\\n{lead_answer}"
        + f"\\n\\n## QA-тестировщик — {qa_model}\\n\\n{qa_answer}\\n")
    path = REPORTS / f"orchestration-{datetime.now():%Y%m%d-%H%M%S}.md"
    path.write_text(report, encoding="utf-8")
    return path

if __name__ == "__main__":
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        raise SystemExit("Не задан OPENROUTER_API_KEY. Создайте ключ: https://openrouter.ai/keys")
    try:
        print(f"Отчёт сохранён: {run_orchestration(key)}")
    except Exception as exc:
        raise SystemExit(f"Ошибка оркестрации: {type(exc).__name__}: {exc}")

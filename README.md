# Контур — расширенный учебный проект

Адаптивный сайт-визитка веб-студии «Контур», расширенный backend на Flask, формой обратной связи, автоматическими тестами и учебным мультиагентным ИИ-оркестратором.

## Состав
- `index.html` — исходная страница проекта с сохранённой визуальной концепцией.
- `static/styles.css` — оформление и адаптивные состояния.
- `static/app.js` — мобильная навигация и отправка формы.
- `app.py` — Flask, API статуса и сохранение заявок.
- `orchestrator.py` — UX-аналитик и редактор работают параллельно; ведущий разработчик собирает план, QA-агент формирует чек-лист.
- `tests/` — тесты API и ресурсов.

## Запуск (Windows / VS Code)
Распакуйте архив, откройте папку в VS Code и выполните в терминале:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Если PowerShell блокирует активацию:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Откройте http://127.0.0.1:8765. Можно также запустить `start.cmd`.

## Тесты
```powershell
python -m unittest discover -s tests -v
```

## ИИ-оркестратор
Нужен API-ключ OpenRouter: https://openrouter.ai/keys. Не публикуйте его и не добавляйте в исходный код.

```powershell
$env:OPENROUTER_API_KEY = "ВАШ_КЛЮЧ"
python orchestrator.py
```

По умолчанию используется `openrouter/free`. Бесплатный маршрутизатор сам выбирает доступную модель, поэтому конкретные Claude/Gemini/GPT не гарантируются. Отчёт появится в `reports/`.

## API
- `GET /api/status` — статус сервиса.
- `POST /api/brief` — JSON с `name`, `email`, `message`; заявка сохраняется в `data/briefs.jsonl`.

## GitHub
Создайте пустой репозиторий и выполните из папки проекта:

```powershell
git init
git add .
git commit -m "Initial Kontur project"
git branch -M main
git remote add origin https://github.com/ВАШ_АККАУНТ/ВАШ_РЕПОЗИТОРИЙ.git
git push -u origin main
```

`.venv`, `data`, `reports` и секреты исключены из Git.

## Ограничения
Email `hello@example.com` и проекты «Верста» и «Белый клён» демонстрационные. Форма сохраняет обращения локально, но не отправляет письма. Оркестратор требует отдельного API-ключа.

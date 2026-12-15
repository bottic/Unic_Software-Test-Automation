# Order App — Лабораторная работа №1

Учебный Python-проект по дисциплине **«Автоматизация тестирования программного обеспечения»** (тема: *«Оптимизация проекта и разработка модульных тестов»*).

## Структура проекта

```text
project/
├── .github/workflows/ci.yml   # GitHub Actions CI (ruff + pytest 100% coverage + benchmark)
├── pyproject.toml             # Конфигурация проекта, pytest, coverage и ruff
├── scripts/benchmark.py       # Замер производительности (timeit + cProfile)
├── src/order_app/
│   ├── __init__.py
│   ├── models.py              # OrderItem, OrderResult, OrderError, PaymentError
│   ├── interfaces.py          # PaymentGateway (Protocol), DefaultPaymentGateway
│   ├── calculator.py          # PriceCalculator (циклы, if/else, match/case, исключения)
│   └── service.py             # OrderService (Dependency Injection, try/except)
└── tests/
    ├── test_calculator.py     # Модульные тесты моделей и калькулятора
    └── test_service.py        # Тесты сервиса с mock-объектами (unittest.mock)
```

## Локальный запуск

```bash
uv sync
uv run ruff check src tests scripts
uv run pytest -v --cov=src/order_app --cov-branch --cov-report=term-missing --cov-fail-under=100 --durations=0
uv run python scripts/benchmark.py
```

## Настройка защиты ветки в GitHub (запрет слияния при ошибках CI)

В настройках репозитория **Settings → Branches → Branch protection rules** (или **Rules → Rulesets**) для ветки `main` включить:
- **Require a pull request before merging**
- **Require status checks to pass before merging** → выбрать `test-and-benchmark`
- **Require branches to be up to date before merging**

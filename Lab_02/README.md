# Лабораторна робота №2. Функції вищого порядку, lambda, композиція

**Варіант 1 — Клієнти інтернет-магазину**

Запис клієнта: `id, name, age, city, purchases`. Конвеєр без мутацій:

1. нормалізувати ім'я в Title Case (`map`);
2. відібрати повнолітніх, `age >= 18` (`filter` + `lambda`);
3. обчислити `total = sum(purchases)` (`map` + `lambda`);
4. підсилити `total` для заданого міста, наприклад `Delhi × 1.1` (`map`);
5. відсортувати за `total` спадно, при рівності — за `id` зростаюче (`sorted`, два ключі);
6. взяти Top-N (`itertools.islice`).

Агрегація через `functools.reduce` рахує `count`, `sum_total` і `avg_total`.

## Структура

```
lab2/
├── main.py            # точка входу
├── app.py             # I/O: CLI-аргументи, читання JSON, друк
├── core.py            # чисті функції: Record, compose/pipe/juxt, трансформації, reduce_stats
├── sample_data.json   # приклад вхідних даних
├── tests/test_core.py # pytest
├── requirements.txt
└── pyproject.toml     # black / ruff / mypy / pytest
```

## Що використано

- `Record` описано як `TypedDict`.
- `compose` (справа наліво), `pipe` (зліва направо), `juxt` реалізовано через `reduce`.
- Конвеєр `build_pipeline` зібрано через `compose`.
- Кожна трансформація повертає нові словники `{**r, ...}`, тож вхідні записи не змінюються.

## Запуск

```powershell
pip install -r requirements.txt
python main.py
python main.py --top 3 --boost-city Delhi --factor 1.1
python main.py --data sample_data.json --top 5 --min-age 21
```

## Перевірки

```powershell
python -m pytest -q
python -m mypy .
python -m ruff check .
python -m black --check .
```

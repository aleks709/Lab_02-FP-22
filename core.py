"""Чисте ядро ЛР2, варіант 1: клієнти інтернет-магазину.

Конвеєр: повнолітні -> сума покупок -> підсилення для міста -> сортування -> Top-N.
Агрегація через functools.reduce: count, sum_total, avg_total.
Жодна функція не змінює вхідні записи.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from functools import reduce
from itertools import islice
from typing import Any, TypedDict


class Record(TypedDict, total=False):
    """Клієнт інтернет-магазину."""

    id: int
    name: str
    age: int
    city: str
    purchases: list[float]
    total: float


class Stats(TypedDict):
    """Результат reduce-агрегації."""

    count: int
    sum_total: float
    avg_total: float


Stage = Callable[[Any], Any]


# ---------- композиція ----------


def compose(*funcs: Stage) -> Stage:
    """compose(f, g, h)(x) == f(g(h(x))) — функції застосовуються справа наліво."""
    return lambda x: reduce(lambda acc, f: f(acc), reversed(funcs), x)


def pipe(*funcs: Stage) -> Stage:
    """pipe(f, g, h)(x) == h(g(f(x))) — функції застосовуються зліва направо."""
    return lambda x: reduce(lambda acc, f: f(acc), funcs, x)


def juxt(*funcs: Stage) -> Callable[[Any], tuple[Any, ...]]:
    """juxt(f, g)(x) == (f(x), g(x))."""
    return lambda x: tuple(f(x) for f in funcs)


# ---------- чисті трансформації (кожна повертає функцію над потоком) ----------


def only_adults(min_age: int = 18) -> Callable[[Iterable[Record]], Iterator[Record]]:
    """filter: лише клієнти з віком >= min_age."""
    return lambda recs: filter(lambda r: int(r.get("age", 0)) >= min_age, recs)


def with_total() -> Callable[[Iterable[Record]], Iterator[Record]]:
    """map: новий запис із полем total = sum(purchases)."""
    return lambda recs: map(
        lambda r: {**r, "total": float(sum(r.get("purchases", []) or []))}, recs
    )


def boost_city(city: str, factor: float) -> Callable[[Iterable[Record]], Iterator[Record]]:
    """map: множить total на factor для клієнтів із заданого міста."""

    def boost(r: Record) -> Record:
        total = float(r.get("total", 0.0))
        new_r: Record = {**r, "total": total * factor if r.get("city") == city else total}
        return new_r

    return lambda recs: map(boost, recs)


def normalize_names() -> Callable[[Iterable[Record]], Iterator[Record]]:
    """map: ім'я у Title Case без зайвих пробілів."""
    return lambda recs: map(lambda r: {**r, "name": str(r.get("name", "")).strip().title()}, recs)


def sort_by_total_desc() -> Callable[[Iterable[Record]], list[Record]]:
    """sorted за двома ключами: total спадно, id зростаюче."""
    return lambda recs: sorted(
        recs, key=lambda r: (-float(r.get("total", 0.0)), int(r.get("id", 0)))
    )


def take(n: int) -> Callable[[Iterable[Record]], list[Record]]:
    """Top-N через itertools.islice."""
    return lambda recs: list(islice(recs, max(n, 0)))


# ---------- reduce-агрегація ----------


def reduce_stats(recs: Iterable[Record]) -> Stats:
    """count, sum_total, avg_total за один прохід reduce."""
    count, sum_total = reduce(
        lambda acc, r: (acc[0] + 1, acc[1] + float(r.get("total", 0.0))),
        recs,
        (0, 0.0),
    )
    return {
        "count": count,
        "sum_total": sum_total,
        "avg_total": sum_total / count if count else 0.0,
    }


# ---------- складання конвеєра ----------


def build_pipeline(
    top_n: int = 2,
    city: str = "Delhi",
    factor: float = 1.1,
    min_age: int = 18,
) -> Callable[[Iterable[Record]], list[Record]]:
    """Збирає конвеєр через compose (останній аргумент виконується першим)."""
    return compose(
        take(top_n),
        sort_by_total_desc(),
        boost_city(city, factor),
        with_total(),
        only_adults(min_age),
        normalize_names(),
    )


def analyze(
    records: Iterable[Record],
    *,
    top_n: int = 2,
    city: str = "Delhi",
    factor: float = 1.1,
    min_age: int = 18,
) -> tuple[list[Record], Stats]:
    """Top-N клієнтів і статистика по всіх відібраних клієнтах (до обрізання Top-N)."""
    rank_all = pipe(
        normalize_names(),
        only_adults(min_age),
        with_total(),
        boost_city(city, factor),
        sort_by_total_desc(),
    )
    ranked: list[Record] = rank_all(records)
    return take(top_n)(ranked), reduce_stats(ranked)

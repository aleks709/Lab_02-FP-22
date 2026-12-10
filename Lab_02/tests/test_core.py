"""Тести ЛР2: Top-N, відсутність мутацій, reduce-агрегація, композиція."""

from __future__ import annotations

from copy import deepcopy

import pytest

from core import (
    Record,
    analyze,
    boost_city,
    build_pipeline,
    compose,
    juxt,
    normalize_names,
    only_adults,
    pipe,
    reduce_stats,
    sort_by_total_desc,
    take,
    with_total,
)


@pytest.fixture
def records() -> list[Record]:
    return [
        {"id": 1, "name": "  alice ", "age": 25, "city": "Delhi", "purchases": [120.0, 80.0]},
        {"id": 2, "name": "bob", "age": 17, "city": "Kyiv", "purchases": [500.0]},
        {"id": 3, "name": "CAROL", "age": 31, "city": "Lviv", "purchases": [100.0, 100.0, 20.0]},
        {"id": 4, "name": "dmytro", "age": 42, "city": "Delhi", "purchases": [50.0, 25.5]},
        {"id": 5, "name": "eva", "age": 19, "city": "Kyiv", "purchases": []},
        {"id": 6, "name": "fedir", "age": 28, "city": "Lviv", "purchases": [220.0]},
    ]


# ---------- Top-N ----------


def test_top_n(records: list[Record]) -> None:
    top = build_pipeline(top_n=2, city="Delhi", factor=1.1)(records)
    assert [r["id"] for r in top] == [1, 3]
    assert top[0]["name"] == "Alice"
    assert top[0]["total"] == pytest.approx(220.0)


def test_tie_breaker_by_id(records: list[Record]) -> None:
    # id 3 і 6 мають однаковий total=220 -> порядок за id зростанням
    top = build_pipeline(top_n=10, city="Nowhere", factor=1.0)(records)
    assert [r["id"] for r in top] == [3, 6, 1, 4, 5]


def test_top_n_larger_than_data_and_zero(records: list[Record]) -> None:
    assert len(build_pipeline(top_n=100)(records)) == 5  # bob (17) відфільтрований
    assert build_pipeline(top_n=0)(records) == []


def test_minors_are_filtered(records: list[Record]) -> None:
    ids = [r["id"] for r in only_adults(18)(records)]
    assert 2 not in ids
    assert ids == [1, 3, 4, 5, 6]


# ---------- відсутність мутацій ----------


def test_no_mutation(records: list[Record]) -> None:
    original = deepcopy(records)
    build_pipeline(top_n=3)(records)
    analyze(records, top_n=3)
    assert records == original
    assert all("total" not in r for r in records)


def test_transforms_return_new_dicts(records: list[Record]) -> None:
    out = list(with_total()(records))
    assert all(new is not old for new, old in zip(out, records, strict=True))


# ---------- reduce_stats ----------


def test_reduce_stats(records: list[Record]) -> None:
    _, stats = analyze(records, top_n=2, city="Delhi", factor=1.1)
    assert stats["count"] == 5
    assert stats["sum_total"] == pytest.approx(220 + 220 + 75.5 * 1.1 + 0 + 220)
    assert stats["avg_total"] == pytest.approx(stats["sum_total"] / 5)


def test_reduce_stats_empty() -> None:
    assert reduce_stats([]) == {"count": 0, "sum_total": 0.0, "avg_total": 0.0}


# ---------- композиція ----------


def test_compose_and_pipe_order() -> None:
    def inc(x: int) -> int:
        return x + 1

    def dbl(x: int) -> int:
        return x * 2

    assert compose(inc, dbl)(3) == 7  # inc(dbl(3))
    assert pipe(inc, dbl)(3) == 8  # dbl(inc(3))
    assert compose()(5) == 5
    assert juxt(inc, dbl)(3) == (4, 6)


def test_compose_equals_manual_chain(records: list[Record]) -> None:
    manual = take(2)(
        sort_by_total_desc()(
            boost_city("Delhi", 1.1)(with_total()(only_adults(18)(normalize_names()(records))))
        )
    )
    assert build_pipeline(top_n=2, city="Delhi", factor=1.1)(records) == manual

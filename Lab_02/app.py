"""Оболонка I/O для ЛР2: читання JSON, аргументи CLI, друк результату."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from core import Record, Stats, analyze

DEFAULT_DATA = Path(__file__).with_name("sample_data.json")


def load_records(path: Path) -> list[Record]:
    """Читає список клієнтів із JSON-файлу."""
    data: list[Record] = json.loads(path.read_text(encoding="utf-8"))
    return data


def render(top: list[Record], stats: Stats) -> None:
    """Друкує Top-N і статистику."""
    print("Top клієнтів:")
    for place, r in enumerate(top, start=1):
        print(f"{place}. #{r['id']:<3} {r['name']:<10} {r['city']:<8} total={r['total']:.2f}")
    print(
        f"count={stats['count']}  sum_total={stats['sum_total']:.2f}  "
        f"avg_total={stats['avg_total']:.2f}"
    )


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="ЛР2: конвеєр над клієнтами інтернет-магазину")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA, help="JSON із клієнтами")
    parser.add_argument("--top", type=int, default=2, help="скільки клієнтів показати")
    parser.add_argument("--boost-city", default="Delhi", help="місто для підсилення суми")
    parser.add_argument("--factor", type=float, default=1.1, help="коефіцієнт підсилення")
    parser.add_argument("--min-age", type=int, default=18, help="мінімальний вік")
    return parser.parse_args(argv)


def run(argv: Sequence[str] | None = None) -> None:
    """Запуск: аргументи -> дані -> чисте ядро -> друк."""
    args = parse_args(argv)
    records = load_records(args.data)
    top, stats = analyze(
        records,
        top_n=args.top,
        city=args.boost_city,
        factor=args.factor,
        min_age=args.min_age,
    )
    render(top, stats)


if __name__ == "__main__":
    run()

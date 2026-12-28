from collections import defaultdict
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

from load_data import load_records


def calc_revenue_rows(records: list[dict]) -> list[float]:
    return [r["price"] * r["quantity"] for r in records]


def sum_values(values: list[float]) -> float:
    return float(sum(values))


def average_values(values: list[float]) -> float:
    return float(sum(values) / len(values)) if values else 0.0


def group_sum(records: list[dict], key: str, revenues: list[float]) -> dict[str, float]:
    totals = defaultdict(float)
    for rec, rev in zip(records, revenues):
        totals[rec[key]] += rev
    return dict(totals)


def top_key(totals: dict[str, float]) -> tuple[str, float]:
    return max(totals.items(), key=lambda item: item[1])


def run_numpy_block(records: list[dict], revenues: list[float]) -> str:
    values = np.array(revenues, dtype=float)
    above_avg = values[values > values.mean()]

    prices = np.array([r["price"] for r in records], dtype=float)
    quantities = np.array([r["quantity"] for r in records], dtype=float)
    table = np.column_stack([prices, quantities])

    lines = [
        "=== NumPy ===",
        f"values.shape: {values.shape}",
        f"mean: {values.mean():.2f}, max: {values.max():.2f}",
        f"above_average count: {len(above_avg)}",
        f"table.shape: {table.shape}",
        "table[:3, :2]:",
        str(table[:3, :2]),
    ]
    text = "\n".join(lines)
    print(text)
    return text


def make_charts(records: list[dict], revenues: list[float]) -> None:
    out_dir = Path("charts")
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Линия по месяцам
    by_month = group_sum(records, "month", revenues)
    months = sorted(by_month.keys())
    month_vals = [by_month[m] for m in months]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(months, month_vals, marker="o", linewidth=2)
    ax.set_title("Выручка по месяцам")
    ax.set_xlabel("Месяц")
    ax.set_ylabel("Выручка")
    plt.xticks(rotation=45)
    fig.savefig(out_dir / "by_month.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 2. Столбцы по категориям (ось Y от 0)
    by_cat = group_sum(records, "category", revenues)
    cats = list(by_cat.keys())
    cat_vals = [by_cat[c] for c in cats]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(cats, cat_vals, color=["#4C72B0", "#55A868", "#C44E52"])
    ax.set_ylim(bottom=0)
    ax.set_title("Выручка по категориям")
    ax.set_xlabel("Категория")
    ax.set_ylabel("Выручка")
    fig.savefig(out_dir / "by_category.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 3. Гистограмма распределения выручки
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(revenues, bins=20, color="#4C72B0", edgecolor="white")
    ax.set_title("Распределение выручки по заказам")
    ax.set_xlabel("Выручка")
    ax.set_ylabel("Количество записей")
    fig.savefig(out_dir / "revenue_hist.png", dpi=160, bbox_inches="tight")
    plt.close(fig)

    # 4. Scatter: цена vs количество
    prices = [r["price"] for r in records]
    qtys = [r["quantity"] for r in records]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(prices, qtys, alpha=0.5, color="#DD8452")
    ax.set_title("Цена за единицу и количество")
    ax.set_xlabel("Цена за единицу")
    ax.set_ylabel("Количество")
    fig.savefig(out_dir / "price_vs_qty.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    records = load_records("data/source.csv")
    revenues = calc_revenue_rows(records)

    total_rev = sum_values(revenues)
    avg_check = average_values(revenues)

    by_cat = group_sum(records, "category", revenues)
    top_cat, top_cat_val = top_key(by_cat)

    by_month = group_sum(records, "month", revenues)
    top_month, top_month_val = top_key(by_month)

    by_gender = group_sum(records, "gender", revenues)
    female_val = by_gender.get("Female", 0.0)
    male_val = by_gender.get("Male", 0.0)

    summary_lines = [
        f"Строк в файле: {len(records)}",
        f"Общая выручка (Price * Quantity): {total_rev:,.0f}".replace(",", " "),
        f"Самая доходная категория: {top_cat} ({top_cat_val:,.0f})".replace(",", " "),
        f"Месяц с максимальной выручкой: {top_month} ({top_month_val:,.0f})".replace(",", " "),
        "Выручка по месяцам:",
    ]
    for m in sorted(by_month.keys()):
        summary_lines.append(f"  {m}: {by_month[m]:,.0f}".replace(",", " "))

    summary_lines.extend([
        f"Сравнение групп (Female vs Male): {female_val:,.0f} vs {male_val:,.0f}".replace(",", " "),
        f"Средний чек (среднее от Price * Quantity): {avg_check:,.2f}".replace(",", " "),
    ])
    summary_text = "\n".join(summary_lines)
    print(summary_text)

    results_dir = Path("results")
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "answers.txt").write_text(summary_text + "\n", encoding="utf-8")

    run_numpy_block(records, revenues)
    make_charts(records, revenues)


if __name__ == "__main__":
    main()
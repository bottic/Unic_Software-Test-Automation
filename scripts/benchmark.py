"""Скрипт проверки производительности сервиса обработки заказов (timeit + cProfile)."""

import cProfile
import io
import pstats
import sys
import timeit
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from order_app import DefaultPaymentGateway, OrderItem, OrderService, PriceCalculator


def run_batch(iterations: int = 10_000) -> float:
    """Выполняет пакетную обработку заказов для замера производительности."""
    service = OrderService(PriceCalculator(), DefaultPaymentGateway())
    items = [
        OrderItem(name="Ноутбук", price=12_000.0, quantity=1),
        OrderItem(name="Мышь", price=1_500.0, quantity=2),
    ]
    total_sum = 0.0
    for _ in range(iterations):
        result = service.checkout(items, promo_code="SAVE20")
        total_sum += result.total
    return total_sum


def main() -> None:
    iterations = 10_000
    elapsed = timeit.timeit(lambda: run_batch(iterations), number=1)
    avg_us = (elapsed / iterations) * 1_000_000
    throughput = iterations / elapsed

    print("=== Проверка производительности (timeit) ===")
    print(f"Итераций:           {iterations}")
    print(f"Общее время:        {elapsed * 1000:.2f} мс")
    print(f"Среднее на заказ:   {avg_us:.2f} мкс")
    print(f"Пропускная способ.: {throughput:,.0f} заказов/сек")
    print()

    print("=== Профилирование вызовов (cProfile, Top-8 по cumtime) ===")
    profiler = cProfile.Profile()
    profiler.enable()
    run_batch(iterations)
    profiler.disable()

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).sort_stats("cumtime")
    stats.print_stats(8)
    print(stream.getvalue().strip())


if __name__ == "__main__":
    main()

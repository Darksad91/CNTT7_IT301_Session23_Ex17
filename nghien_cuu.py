"""Nghiên cứu mở rộng: so sánh số bước đếm được và thời gian chạy thật bằng timeit."""

import platform
import random
import timeit

from dem_buoc import dup_pairs, dup_set, dup_sorted, step_ratios, steps_table


def measure_min_time(func, data, number=1, repeat=5):
    """Đo thời gian nhỏ nhất cho một lần gọi func(data), tạo dữ liệu ngoài phần bấm giờ."""
    timer = timeit.Timer(lambda: func(data))
    samples = timer.repeat(repeat=repeat, number=number)
    return min(samples) / number


def main():
    sizes = [1000, 2000, 4000, 8000]
    print(f"Python: {platform.python_version()} | Hệ thống: {platform.platform()} | CPU: {platform.processor()}")
    print()

    datasets = {n: list(range(n)) for n in sizes}
    benchmarks = [
        ("dup_pairs", dup_pairs, 1, 3),
        ("dup_sorted", dup_sorted, 300, 5),
        ("dup_set", dup_set, 300, 5),
    ]

    for name, func, number, repeat in benchmarks:
        rows = steps_table(func, sizes)
        s_ratios = step_ratios(rows)
        times = [measure_min_time(func, datasets[n], number=number, repeat=repeat) for n in sizes]
        t_ratios = [times[i] / times[i - 1] for i in range(1, len(times))]

        print(f"=== {name} ===")
        for idx, n in enumerate(sizes):
            sr = "-" if idx == 0 else f"{s_ratios[idx - 1]:.2f}"
            tr = "-" if idx == 0 else f"{t_ratios[idx - 1]:.2f}"
            print(f"  n={n:4d} | bước={rows[idx][1]:8d} (tỉ lệ {sr:>4s}) | thời gian={times[idx] * 1000:9.4f} ms (tỉ lệ {tr:>4s})")
        print()

    n_sort = 8000
    sorted_data = list(range(n_sort))
    shuffled_data = list(range(n_sort))
    random.Random(1).shuffle(shuffled_data)

    t_sorted = measure_min_time(sorted, sorted_data, number=300, repeat=7)
    t_shuffled = measure_min_time(sorted, shuffled_data, number=300, repeat=7)
    print(f"=== Đo riêng sorted ở n={n_sort} ===")
    print(f"  Đã xếp sẵn : {t_sorted * 1000:.4f} ms")
    print(f"  Bị xáo trộn: {t_shuffled * 1000:.4f} ms (chậm hơn {t_shuffled / t_sorted:.2f} lần)")


if __name__ == "__main__":
    main()

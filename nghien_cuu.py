"""Nghiên cứu mở rộng: so sánh dict.setdefault, collections.defaultdict và collections.Counter."""
from collections import Counter, defaultdict
import timeit
from bao_cao_giao_dich import report_fast, workload


def report_defaultdict(transactions, k):
    """Viết lại report_fast dùng collections.defaultdict(lambda: [0, 0])."""
    if not isinstance(k, int) or isinstance(k, bool) or k < 1:
        raise ValueError("Ngưỡng phải là số nguyên từ 1 trở lên")
    stats = defaultdict(lambda: [0, 0])
    for customer, amount in transactions:
        code = customer.strip().upper()
        entry = stats[code]  # Tự động tạo [0, 0] nếu chưa có khóa
        if amount > 0:
            entry[0] += 1
            entry[1] += amount
    return [(code, count, total) for code, (count, total) in stats.items() if count >= k]


def count_with_counter(transactions):
    """Đếm số giao dịch hợp lệ của từng khách bằng collections.Counter."""
    return Counter(customer.strip().upper() for customer, amount in transactions if amount > 0)


if __name__ == "__main__":
    data = workload(400000)
    k = 4

    r_fast = report_fast(data, k)
    r_dd = report_defaultdict(data, k)
    c_counts = count_with_counter(data)

    print("report_fast == report_defaultdict:", r_fast == r_dd)
    print("Số khách khớp Counter:", len(r_fast) == len(c_counts))
    print("Top 3 khách nhiều giao dịch nhất:", c_counts.most_common(3))

    t_fast = min(timeit.repeat(lambda: report_fast(data, k), repeat=3, number=1)) * 1000
    t_dd = min(timeit.repeat(lambda: report_defaultdict(data, k), repeat=3, number=1)) * 1000
    t_counter = min(timeit.repeat(lambda: count_with_counter(data), repeat=3, number=1)) * 1000
    print(f"Thời gian (400.000 GD): setdefault={t_fast:.1f}ms | defaultdict={t_dd:.1f}ms | Counter={t_counter:.1f}ms")
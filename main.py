"""Chương trình menu dòng lệnh báo cáo giao dịch VPBank. Chạy: python main.py"""
from bao_cao_giao_dich import make_transactions, report_fast, add_transaction, parse_k, benchmark

SIZES = (2000, 4000, 8000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VPBANK - BÁO CÁO GIAO DỊCH =====")
    print("1. Xem số giao dịch")
    print("2. Thêm giao dịch")
    print("3. Báo cáo khách giao dịch nhiều lần")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def _format_vnd(amount):
    """Định dạng số tiền ngăn cách hàng nghìn bằng dấu chấm (ví dụ: 1.000.000đ)."""
    return f"{amount:,}".replace(",", ".") + "đ"


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    transactions = make_transactions()

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        match choice:
            case "1":
                print(f"Đang có {len(transactions)} giao dịch.")

            case "2":
                customer_text = input("Mã khách: ")
                amount_text = input("Số tiền: ")
                try:
                    code = add_transaction(transactions, customer_text, amount_text)
                    print(f"Đã thêm giao dịch của {code}.")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "3":
                k_text = input("Ngưỡng số giao dịch: ")
                try:
                    k = parse_k(k_text)
                    rows = report_fast(transactions, k)
                    if not rows:
                        print("Không có khách nào đạt ngưỡng.")
                    else:
                        for code, count, total in rows:
                            print(f"{code}: {count} giao dịch, {_format_vnd(total)}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            case "4":
                rows = benchmark(SIZES)
                print("n | bản cũ (ms) | bản mới (ms)")
                for n, ms_slow, ms_fast in rows:
                    print(f"{n} | {ms_slow} | {ms_fast}")

            case "5":
                print("Đã xuất báo cáo. Tạm biệt!")
                break

            case _:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
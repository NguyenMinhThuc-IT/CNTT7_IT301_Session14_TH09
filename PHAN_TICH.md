# Phân tích và thiết kế: báo cáo giao dịch VPBank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem số giao dịch** | Chọn `"1"` (`str`). | `Đang có <số> giao dịch.` | — |
| **2. Thêm giao dịch** | Chọn `"2"`, nhập `Mã khách` (`str`) và `Số tiền` (`str`). | `Đã thêm giao dịch của <MÃ>.` (chuẩn hóa chữ hoa, bỏ khoảng trắng). | **Bẫy mã sai:** `Lỗi: Mã khách phải là KH và 2 đến 6 chữ số`. **Bẫy tiền 0, âm, số thực, rỗng:** `Lỗi: Số tiền phải là số nguyên dương`. |
| **3. Báo cáo khách giao dịch nhiều lần** | Chọn `"3"`, nhập `Ngưỡng số giao dịch` (`str`). | Mỗi khách một dòng `<MÃ>: <số> giao dịch, <tiền>đ` (theo thứ tự xuất hiện lần đầu, kể cả giao dịch đầu lỗi — **Bẫy 2**). | **Bẫy 3 (ngưỡng 0, âm, số thực, chuỗi):** `Lỗi: Ngưỡng phải là số nguyên từ 1 trở lên`. **Không có khách đạt ngưỡng:** `Không có khách nào đạt ngưỡng.`. |
| **4. Đo bản cũ và bản mới** | Chọn `"4"` (`str`). | Bảng đo `n \| bản cũ (ms) \| bản mới (ms)` cho `n = 2000, 4000, 8000`. | **Bẫy 5:** `report_fast` chạy `400.000` giao dịch của `100.000` khách trong `< 2 giây`. |
| **5. Thoát & Menu sai** | Chọn `"5"` hoặc chuỗi ngoài `1..5` (`str`). | `Đã xuất báo cáo. Tạm biệt!` và thoát. | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`. |

## 2. Luồng chương trình

1. Khởi tạo `transactions = make_transactions()` (10 giao dịch mẫu).
2. Vòng lặp `while True`: gọi `show_menu()`, đọc `choice`, rẽ nhánh bằng `match choice:`:
   - `case "1":` in `Đang có {len(transactions)} giao dịch.`.
   - `case "2":` đọc mã khách, số tiền; gọi `add_transaction(...)` trong `try...except ValueError`.
   - `case "3":` đọc ngưỡng `k`, gọi `parse_k(k_text)` rồi `report_fast(transactions, k)` trong `try...except ValueError`. Định dạng tiền có dấu chấm ngăn cách hàng nghìn.
   - `case "4":` gọi `benchmark((2000, 4000, 8000))` và in bảng 3 cột.
   - `case "5":` in `Đã xuất báo cáo. Tạm biệt!` rồi `break`.
   - `case _:` in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Số đo trên máy của bạn

Python `3.12+`, Ubuntu Linux (`x86_64`).

| n | bản cũ (ms) | bản mới (ms) |
|---|---|---|
| 2000 | 65.1 | 0.43 |
| 4000 | 256.8 | 1.0 |
| 8000 | 1077.5 | 1.55 |

## 4. Phân tích `report_slow`

Gọi $n$ là số giao dịch và $m$ là số khách hàng khác nhau ($m \le n$). `report_slow` có **hai chỗ duyệt** cực kỳ tốn kém:
1. **Vòng lặp đầu tiên (gom danh sách `customers` không trùng):** Dùng `if code not in customers:` trên một `list`. Phép kiểm tra `not in` trên `list` phải duyệt tuần tự qua tối đa $m$ phần tử đã lưu. Qua $n$ giao dịch, tổng số phép so sánh lên tới **$O(n \cdot m)$** (xấu nhất $O(n^2)$ khi $m \approx n$).
2. **Vòng lặp thứ hai (đếm và cộng tiền cho từng khách):** Với mỗi trong $m$ khách, chương trình lại duyệt lại toàn bộ $n$ giao dịch từ đầu tới cuối $\rightarrow$ thực hiện đúng **$m \cdot n$** phép so sánh.

- **Tổng độ phức tạp thời gian:** **$O(n \cdot m)$** (với dữ liệu `workload(n)` có $m = n / 4$ thì thành **$O(n^2)$**). Khi $n$ tăng gấp đôi, thời gian chạy tăng gấp ~4 lần.

## 5. Thiết kế `report_fast`

- **Ý tưởng:** Chỉ duyệt qua `transactions` đúng **một lượt duy nhất**. Dùng `dict` `stats` ánh xạ `mã_khách -> [số_giao_dịch_hợp_lệ, tổng_tiền]`. Nhờ `stats.setdefault(code, [0, 0])`, ngay khi gặp khách lần đầu (dù giao dịch đầu là `0` hay âm), khóa đã được chèn vào `dict` để giữ nguyên vị trí theo thứ tự xuất hiện đầu tiên; sau đó chỉ cộng dồn nếu `amount > 0`.
- **Cấu trúc `stats` sau khi duyệt 10 giao dịch mẫu:**
  - `KH01`: `[3, 1000000]` (từ 500k + 300k + 200k)
  - `KH02`: `[3, 270000]` (từ 120k + 80k + 70k; bỏ qua -5k)
  - `KH03`: `[1, 50000]` (lần đầu là `0` vẫn giữ vị trí thứ 3; lần sau +50k)
  - `KH04`: `[1, 1000000]`
- **Độ phức tạp:** Thời gian **$O(n)$** trung bình; bộ nhớ phụ **$O(m)$**.

## 6. Nghiên cứu mở rộng

- **`collections.defaultdict`:** Là lớp con của `dict`, nhận một hàm tạo mặc định (`default_factory`, ví dụ `lambda: [0, 0]`). Khi truy cập khóa chưa tồn tại `stats[code]`, nó tự động tạo giá trị mặc định thay vì ném `KeyError` (không cần gọi `setdefault`).
- **`collections.Counter`:** Là lớp con của `dict` chuyên dùng để đếm tần suất phần tử. Phương thức **`most_common(k)`** trả về danh sách `k` phần tử xuất hiện nhiều nhất dạng `[(khóa, số_lần), ...]`.
- **Thực nghiệm (`nghien_cuu.py` trên `400.000` giao dịch):**
  - Ba cách (`dict.setdefault`, `defaultdict`, `Counter`) cho kết quả hoàn toàn khớp nhau.
  - `defaultdict` thường nhanh tương đương hoặc nhỉnh hơn nhẹ so với `setdefault` vì không phải tạo object list mặc định `[0, 0]` ở mỗi vòng lặp khi khóa đã tồn tại. `Counter` cực kỳ tiện lợi khi chỉ cần đếm tần suất và lấy `most_common(3)`.
- **Nguồn tham khảo:** Tài liệu chuẩn Python (`docs.python.org/3/library/collections.html`) và AI hỗ trợ giải thích phần nghiên cứu mở rộng.
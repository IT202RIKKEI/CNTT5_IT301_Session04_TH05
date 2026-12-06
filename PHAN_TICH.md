# Phân tích và thiết kế: Lịch sử ví ZaloPay (`PHAN_TICH.md`)

## 1. Input / Output và các bẫy dữ liệu

| Chức năng / Nghiệp vụ | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo / Xử lý trong các bẫy |
|---|---|---|---|
| Chức năng 1 — Xem số dư & khoản chi lớn nhất (`summary`) | Danh sách giao dịch `txs` (`list[list]`) | In `Số dư: <tiền> (tính bằng <đệ quy/vòng lặp>, <n> giao dịch)` và (nếu `n <= 500`) in `Khoản chi lớn nhất: <mã> <tiền>` | Không có khoản chi (`largest_spend` trả `None`): in `Khoản chi lớn nhất: chưa có khoản chi nào.`. Lịch sử dài (`> 500` giao dịch): tự dùng `net_loop`, không `RecursionError`, bỏ qua in khoản chi đệ quy. |
| Chức năng 2 — Nạp hoặc chi (`add_tx`) | `kind_text` (`str`), `amount_text` (`str`) | Thêm `[ZPxxx, LOẠI, số_tiền]` vào cuối `txs`; in `Đã ghi <mã>. Số dư: <tiền>` | Loại sai: `Lỗi: Loại phải là NAP hoặc CHI`. Tiền không phải số nguyên dương: `Lỗi: Số tiền phải là số nguyên dương`. Chi vượt số dư: `Lỗi: Số dư không đủ: còn <tiền>` (chi đúng bằng số dư thì hợp lệ). Lịch sử `txs` giữ nguyên khi lỗi. |
| Chức năng 3 — Nạp lịch sử dài | Không cần nhập thêm (gọi `make_big_txs(20000)`) | Nối 20.000 giao dịch giả lập vào `txs`; in tổng số giao dịch hiện tại | Lịch sử tăng mạnh (ví dụ 20.000 hoặc 100.000 giao dịch): `balance()` chuyển sang `vòng lặp`, chạy nhanh, không `RecursionError`. |
| Chức năng 4 — Đo đệ quy và vòng lặp (`benchmark_menu`) | Kích thước `SIZES = (200, 400, 800)` và thử `5000` giao dịch | In bảng `n \| đệ quy (ms) \| vòng lặp (ms)` và dòng `Đệ quy với 5000 giao dịch: gặp RecursionError` | Đảm bảo `recursion_fails(5000)` bắt `RecursionError` và trả `True` thay vì làm sập chương trình. |
| Chức năng 5 — Thoát | Chọn `5` | In lời chào kết thúc và thoát vòng lặp `while True` | Chọn sai menu chính: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và hỏi lại, không dừng chương trình. |

---

## 2. Luồng chương trình

1. Khởi tạo lịch sử giao dịch ban đầu bằng `txs = make_txs()` (6 giao dịch mẫu, số dư `411.000đ`).
2. Vào vòng lặp `while True` trong `main()`:
   * Gọi `show_menu()` để in menu 5 chức năng.
   * Đọc lựa chọn từ người dùng (`input(...).strip()`).
   * Bọc các thao tác nghiệp vụ trong khối `try ... except ValueError as err:` để in `Lỗi: {err}` khi dữ liệu nhập không hợp lệ mà không làm dừng chương trình.
3. Xử lý từng nhánh:
   * `1`: Gọi `summary(txs)` $\rightarrow$ gọi `balance(txs)` để lấy `(số_dư, cách_tính)` và (nếu `len(txs) <= RECURSION_SAFE`) gọi `largest_spend(txs)`.
   * `2`: Nhập loại và số tiền $\rightarrow$ gọi `add_tx(txs, kind_text, amount_text)` $\rightarrow$ tính lại số dư và in kết quả.
   * `3`: Nối `make_big_txs(20000)` vào `txs` và in tổng số giao dịch hiện tại.
   * `4`: Gọi `benchmark_menu()` $\rightarrow$ chạy `benchmark((200, 400, 800))` và `recursion_fails(5000)`.
   * `5`: In thông báo tạm biệt và `break` khỏi vòng lặp.
   * Khác `1..5`: In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và tiếp tục vòng lặp.

---

## 3. Phân tích đệ quy & Call Stack

### Tổng quan hai hàm đệ quy theo chỉ số

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| `net_rec(txs, i=0)` | `i >= len(txs)` $\rightarrow$ trả về `0` | Lấy giao dịch `txs[i]`, tính `delta` (`+amount` nếu `"NAP"`, `-amount` nếu `"CHI"`), trả về `delta + net_rec(txs, i + 1)` | Chỉ số `i` tăng thêm `1` sau mỗi lời gọi và `len(txs)` hữu hạn nên chắc chắn đạt `i >= len(txs)`. |
| `largest_spend(txs, i=0)` | `i >= len(txs)` $\rightarrow$ trả về `None` | Gọi `best_rest = largest_spend(txs, i + 1)`; nếu `txs[i]` là `"CHI"` và (`best_rest is None` hoặc `txs[i][2] >= best_rest[2]`) thì trả `txs[i]`, ngược lại trả `best_rest` | Chỉ số `i` tăng dần tới `len(txs)` (hữu hạn) nên luôn chạm điểm dừng `i >= len(txs)`. |

### Call stack của `net_rec` với 3 giao dịch

Giả sử `txs` có 3 giao dịch:
* `txs[0]`: `["ZP001", "NAP", 500000]`
* `txs[1]`: `["ZP002", "CHI", 45000]`
* `txs[2]`: `["ZP003", "CHI", 120000]`

**Giai đoạn đi xuống (mở khung ngăn xếp):**
1. `net_rec(txs, i=0)` $\rightarrow$ `delta = +500000`, chờ `net_rec(txs, i=1)`
2. `net_rec(txs, i=1)` $\rightarrow$ `delta = -45000`, chờ `net_rec(txs, i=2)`
3. `net_rec(txs, i=2)` $\rightarrow$ `delta = -120000`, chờ `net_rec(txs, i=3)`
4. `net_rec(txs, i=3)` $\rightarrow$ chạm `i >= 3` (điểm dừng), trả về `0`.

**Giai đoạn quay lui (cộng dồn và thu hồi khung):**
* Tầng `i=3` trả `0` về tầng `i=2` $\rightarrow$ `-120000 + 0 = -120000`
* Tầng `i=2` trả `-120000` về tầng `i=1` $\rightarrow$ `-45000 + (-120000) = -165000`
* Tầng `i=1` trả `-165000` về tầng `i=0` $\rightarrow$ `500000 + (-165000) = 335000`

### Độ sâu stack, bộ nhớ phụ và nguyên nhân `RecursionError` ở 5.000 giao dịch

* **Số khung trên stack cùng lúc:** Với danh sách `n` giao dịch, `net_rec` tạo `n + 1` khung gọi hàm (từ `i = 0` đến `i = n`).
* **Bộ nhớ phụ (Auxiliary Space):** $O(n)$ do mỗi lời gọi đệ quy chiếm một frame trên call stack của Python (dù không cắt list `txs[i:]` nên không tốn thêm $O(n^2)$ bộ nhớ copy list).
* **Vì sao 5.000 giao dịch gây `RecursionError`:** Giới hạn đệ quy mặc định của CPython (`sys.getrecursionlimit()`) thường là `1000` khung. Khi chạy `net_rec` trên 5.000 giao dịch, cần tới ~5.001 khung lồng nhau, vượt quá giới hạn `1000` nên Python ném ra `RecursionError: maximum recursion depth exceeded`.

---

## 4. So sánh Đệ quy và Vòng lặp

### Bảng đo thời gian (mẫu minh họa định dạng — chạy `python main.py` chọn `4` để lấy số đo thực tế trên máy của bạn)

| n | đệ quy (ms) | vòng lặp (ms) |
|---|---|---|
| 200 | *(chạy chức năng 4 để điền số thực tế)* | *(chạy chức năng 4 để điền số thực tế)* |
| 400 | *(chạy chức năng 4 để điền số thực tế)* | *(chạy chức năng 4 để điền số thực tế)* |
| 800 | *(chạy chức năng 4 để điền số thực tế)* | *(chạy chức năng 4 để điền số thực tế)* |

### So sánh tổng quan và lý do không tăng giới hạn đệ quy

* **Thời gian:** Cả `net_rec` và `net_loop` đều duyệt qua từng phần tử nên có độ phức tạp thời gian $O(n)$, nhưng `net_loop` thường nhanh hơn vì tránh chi phí tạo nhiều stack frame và lời gọi hàm liên tiếp.
* **Bộ nhớ:** `net_loop` chỉ dùng vài biến cục bộ nên bộ nhớ phụ là $O(1)$, trong khi `net_rec` tốn $O(n)$ cho call stack.
* **Độ an toàn:** `net_loop` an toàn cho lịch sử lớn (20.000 – 100.000+ giao dịch), còn `net_rec` chỉ an toàn khi `len(txs) <= RECURSION_SAFE` (`500`).
* **Vì sao không sửa bằng cách tăng `sys.setrecursionlimit()`:** Tăng giới hạn đệ quy không giải quyết triệt để bản chất $O(n)$ bộ nhớ stack; nếu lịch sử tiếp tục phình to (ví dụ hàng trăm nghìn giao dịch) vẫn có thể gây `RecursionError` hoặc làm tràn bộ nhớ/crash tiến trình ở tầng C. Kết hợp ngưỡng `RECURSION_SAFE` để chuyển sang `net_loop` vừa giữ được logic đệ quy cho dữ liệu nhỏ, vừa đảm bảo ổn định cho dữ liệu lớn.
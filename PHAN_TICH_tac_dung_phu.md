# Phân tích lỗi: `check_input` (KiotViet, công cụ kiểm tra tác dụng phụ)

> Đề không kèm file test, nên 7 test trong `test_kiem_tra_tac_dung_phu.py` là mình tự viết.

Mã cũ có **năm lỗi**: (a) `before = list(args)` không chụp từng tham số nên bản chụp trỏ vào đúng các list thật; (b) `return "giữ nguyên dữ liệu"` thụt lề nằm **trong** vòng `for`; (c) `enumerate` đếm từ 0; (d) không bắt lỗi của hàm; (e) không thêm `(hàm báo <tên lỗi>)`.

## 1. `before[0]` và `args[0]` với `ai_cheapest`, `([30, 10, 20], 2)`

Sau `before = list(args)`, `before` là list mới chứa **chính các đối tượng** trong `args`: `before[0] is args[0]` là **`True`** (cùng một danh sách). Khi hàm gọi `prices.sort()`, danh sách đó đổi thành `[10, 20, 30]`, nên **cả `before[0]` và `args[0]` đều là `[10, 20, 30]`** sau lời gọi. Bản "chụp" đổi theo, không còn là dữ liệu trước lời gọi.

## 2. Vì sao `old != new` luôn `False`

Vì `old` và `new` là **cùng một đối tượng**, nên so sánh luôn bằng nhau. Phải chụp **từng tham số** thành bản sao độc lập: list thì `list(...)`, dict thì `dict(...)`, kiểu khác giữ nguyên. Viết thành `before = [snapshot(arg) for arg in args]` với hàm phụ `snapshot`. Lúc đó `before[0]` giữ `[30, 10, 20]` còn `args[0]` thành `[10, 20, 30]`, so sánh ra khác nhau.

## 3. `return "giữ nguyên dữ liệu"` thụt lề ở đâu

Nó thụt lề **cùng mức với `if old != new:`**, tức nằm **trong thân vòng `for`**. Vòng lặp chạy xong **tham số đầu tiên** là gặp `return` và thoát. Hậu quả: hàm có hai tham số chỉ được xét tham số thứ nhất (tham số thứ hai bị sửa vẫn báo "giữ nguyên"). Phải đặt `return` **sau vòng `for`** (thụt lề ngang `for`) để chỉ trả khi đã xét hết mọi tham số.

## 4. Số thứ tự đếm từ mấy

`enumerate(zip(before, args))` mặc định đếm từ **0**, nên tham số đầu tiên báo là "thứ 0". Sửa: `enumerate(..., start=1)`.

## 5. `ai_first([])` làm công cụ dừng

`prices[0]` trên list rỗng ném `IndexError`; mã cũ gọi `func(*args)` **không có `try`**, nên ngoại lệ lan lên và làm cả chương trình dừng với Traceback. Sau khi sửa: gọi trong `try ... except Exception as error`, ghi `note = f" (hàm báo {type(error).__name__})"`, rồi **vẫn kiểm tra dữ liệu** và thêm `note` vào cuối chuỗi. `ai_first([])` cho `giữ nguyên dữ liệu (hàm báo IndexError)`.

Hàm vừa sửa dữ liệu vừa báo lỗi, ví dụ `def f(items): items.append(1); return items[10]`: `check_input(f, ([5],))` cho **`sửa tham số thứ 1: [5] → [5, 1] (hàm báo IndexError)`** (đã chạy thật). Điều này đúng với lời nhắc: hàm báo lỗi vẫn có thể đã sửa dữ liệu trước khi lỗi xảy ra.

## 6. Hàm nào có tác dụng phụ và cách viết lại (một dòng, không sửa trong tệp)

| Hàm | Tác dụng phụ? | Viết lại không sửa dữ liệu người gọi |
|---|---|---|
| `ai_cheapest` | **Có**: `prices.sort()` xếp lại list gốc | `return sorted(prices)[:k]` |
| `ai_merge` | **Có**: `day_orders.append(...)` thêm vào list gốc (khi ca đêm có đơn) | `return day_orders + night_orders` |
| `ai_restock` | **Có**: `stock[code] = ...` sửa dict gốc | `return {**stock, code: stock.get(code, 0) + quantity}` |
| `ai_first` | Không (chỉ đọc `prices[0]`; báo lỗi với list rỗng nhưng không sửa gì) | giữ nguyên |

(`total` cũng không có tác dụng phụ.) Mình đã chạy ba cách viết lại trên dữ liệu mẫu: kết quả đúng và dữ liệu gốc không đổi (`[30, 10, 20]`, `[101, 102]`, `{'SP01': 5}`).

## 7. Vì sao `ai_merge([101, 102], [])` báo "giữ nguyên"

Ca đêm rỗng thì vòng `for order in night_orders` không chạy lần nào, nên `append` không được gọi và dữ liệu thật sự không đổi: công cụ báo đúng cho **lần chạy đó**, nhưng hàm vẫn có tác dụng phụ ở dữ liệu khác. Bài học chọn dữ liệu thử: phải có ca **đi qua đường code gây tác dụng phụ** (ở đây ca đêm có ít nhất một đơn). Một ca rỗng hay ca biên "không làm gì" sẽ che lỗi, nên cần thử cả ca bình thường và ca biên, không chỉ ca biên.

## 8. Năm bộ thử (đã chạy thật)

| # | Hàm thử | Mong đợi | Kết quả thật (mã mới) | Mã cũ |
|---|---|---|---|---|
| 1 | sửa tham số thứ hai: `b.append(1)` với `([], [])` | `sửa tham số thứ 2: [] → [1]` | `sửa tham số thứ 2: [] → [1]` | `giữ nguyên dữ liệu` (sai) |
| 2 | sửa cả hai tham số | chỉ báo tham số đầu tiên: `sửa tham số thứ 1: [] → [1]` | `sửa tham số thứ 1: [] → [1]` | `giữ nguyên dữ liệu` (sai) |
| 3 | tham số không phải list: `(5, "abc", (1, 2))` | `giữ nguyên dữ liệu` | `giữ nguyên dữ liệu` | `giữ nguyên dữ liệu` |
| 4 | hàm không tham số: `lambda: 1` với `()` | `giữ nguyên dữ liệu` | `giữ nguyên dữ liệu` | `None` (vòng lặp không chạy nên hàm không trả gì) |
| 5 | sửa rồi trả lại như cũ: `a.append(1); a.pop()` | `giữ nguyên dữ liệu` | `giữ nguyên dữ liệu` | `giữ nguyên dữ liệu` |

## 9. Giới hạn của công cụ (cần biết)

Chụp bằng `list(...)`/`dict(...)` chỉ là bản sao **nông** (đề quy định, không dùng `copy`): nếu hàm sửa **bên trong** một phần tử là list (ví dụ `data[0].append(1)` với `data = [[1], [2]]`), bản chụp dùng chung phần tử đó nên không phát hiện. Tham số kiểu `set` hoặc đối tượng tự định nghĩa cũng không được chụp (kiểu khác giữ nguyên). Và bộ #5 cho thấy công cụ chỉ so trạng thái **trước và sau**, không biết hàm đã từng sửa tạm.

## 10. Kiểm tra

`python kiem_tra_tac_dung_phu.py` in đúng 6 dòng của đề; `pytest -q`: 7 test xanh (mình tự viết).

# Phân tích và thiết kế: lịch suất chiếu Galaxy

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
| --- | --- | --- | --- |
| 1\. Xem suất chiếu | `sub: str` (`"1"` hoặc `"2"`) | Danh sách `mã \| giờ \| tên phim \| số ghế trống` (0 ghế in `Hết vé`) và `(xếp xong sau <k> lượt)` | Menu phụ sai: `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.`<br>Bẫy 1: cùng ghế trống xếp mã tăng dần (`S1` trước `S5`).<br>Bẫy 2: đã xếp chạy 1 lượt, lệch 1 cặp chạy 2 lượt.<br>Bẫy 5: không sửa lịch gốc. |
| 2\. Thêm suất chiếu | `code: str`, `film: str`, `time_text: str`, `seats_text: str` | `Đã thêm suất <MÃ>` | Mã trống/trùng: `Lỗi: Mã suất trống hoặc đã có: <mã>`<br>Tên phim trống: `Lỗi: Tên phim không được để trống`<br>Bẫy 3 (giờ sai `07:59`, `24:00`, `9:15`, `09:60`, `09-15`, chữ): `Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59`<br>Ghế sai: `Lỗi: Số ghế phải là số nguyên từ 0 đến 200` |
| 3\. Đặt vé | `code: str`, `qty_text: str` | `Đã đặt vé thành công. Còn <k> ghế trống.` | Bẫy 4: không tìm thấy mã → `Lỗi: Không có suất <mã>`; số vé ngoài 1–10 hoặc không phải số → `Lỗi: Số vé phải từ 1 đến 10`; quá số ghế còn → `Lỗi: Suất <mã> chỉ còn <k> ghế` (không đổi dữ liệu). |
| 4\. Thoát | `choice: str` (`"4"`) | `Tạm biệt!` | Menu chính sai: `Lựa chọn không hợp lệ.` |

## 2. Luồng chương trình (cả menu phụ)

1. Khởi tạo `shows = make_shows()`.
2. Vòng lặp menu chính (`while True`):
   * In menu chính, đọc `choice`.
   * `choice == "1"`:
     * In menu phụ (`1. Theo giờ chiếu`, `2. Theo ghế trống`), đọc `sub`.
     * Nếu `sub` khác `"1"`, `"2"` → in thông báo lỗi menu phụ và quay lại menu chính.
     * Gọi `sort_shows(shows, mode)` → in từng suất đã xếp + `(xếp xong sau <k> lượt)`.
   * `choice == "2"`: đọc 4 trường, gọi `add_show` trong `try/except ValueError`.
   * `choice == "3"`: đọc mã suất và số vé, gọi `book` trong `try/except ValueError`.
   * `choice == "4"`: in `Tạm biệt!` và `break`.
   * Trường hợp khác: in `Lựa chọn không hợp lệ.`.

## 3. Hàm so sánh cho hai cách xếp

Hàm `_comes_before(show_a, show_b, mode)` trả về `True` nếu `show_a` đứng trước `show_b`:

* **Theo giờ chiếu (`mode == "gio"`):**
  * Nếu `show_a[2] != show_b[2]`: trả về `show_a[2] < show_b[2]` (giờ tăng dần, so sánh chuỗi `HH:MM` hợp lệ vì luôn đủ 5 ký tự có số 0 đứng trước).
  * Ngược lại (cùng giờ): trả về `show_a[0].upper() < show_b[0].upper()` (mã tăng dần).
* **Theo ghế trống (`mode == "ghe"`):**
  * Nếu `show_a[3] != show_b[3]`: trả về `show_a[3] > show_b[3]` (ghế trống giảm dần).
  * Ngược lại (cùng số ghế trống): trả về `show_a[0].upper() < show_b[0].upper()` (mã tăng dần).

## 4. Bubble sort có cờ: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước

* **B1:** Tạo bản chép `result = [list(show) for show in shows]` để không sửa lịch gốc. Gọi `n = len(result)`. Nếu `n <= 1` trả về `(result, 0 if n == 0 else 1)`.
* **B2:** Khởi tạo `passes = 0`.
* **B3:** Lặp `i` từ `0` đến `n - 2`:
  * Đặt `swapped = False`, tăng `passes += 1`.
  * Lặp `j` từ `0` đến `n - 2 - i`:
    * Nếu `_comes_before(result[j + 1], result[j], mode)` thì đổi chỗ `result[j]` và `result[j + 1]`, đặt `swapped = True`.
  * Nếu `not swapped` thì `break` (dừng sớm).
* **B4:** Trả về `(result, passes)`.

### Lưu đồ

```text
[Bắt đầu] -> [Chép result, n = len(result), passes = 0]
                     |
                     v
            (i = 0 .. n-2 ?) --Hết--> [Trả (result, passes)]
                     | Còn
                     v
       [swapped = False; passes += 1]
                     |
                     v
          (j = 0 .. n-2-i ?) --Hết--+
                     | Còn          |
                     v              |
     (result[j+1] trước result[j]?) |
           | Đúng        | Sai      |
           v             |          |
     [Đổi chỗ; swapped=True]        |
           +-------------+          |
                     v              |
                (j += 1)            |
                                    v
                       (swapped == False?) --Đúng--> [break -> Trả]
                                    | Sai
                                    v
                                 (i += 1)
```

### Chạy tay xếp theo giờ (`mode = "gio"`) trên 5 suất mẫu

Ban đầu: `[S1(19:30), S2(09:15), S3(14:00), S4(10:45), S5(21:50)]`

* **Lượt 1 (`passes = 1`, `j = 0..3`):**
  * `S1 > S2` → đổi chỗ: `[S2, S1, S3, S4, S5]`
  * `S1 > S3` → đổi chỗ: `[S2, S3, S1, S4, S5]`
  * `S1 > S4` → đổi chỗ: `[S2, S3, S4, S1, S5]`
  * `S1 < S5` → giữ nguyên.
  * Kết thúc lượt 1: `[S2(09:15), S3(14:00), S4(10:45), S1(19:30), S5(21:50)]`, `swapped = True`.
* **Lượt 2 (`passes = 2`, `j = 0..2`):**
  * `S2 < S3` → giữ nguyên.
  * `S3 > S4` → đổi chỗ: `[S2, S4, S3, S1, S5]`
  * `S3 < S1` → giữ nguyên.
  * Kết thúc lượt 2: `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, `swapped = True`.
* **Lượt 3 (`passes = 3`, `j = 0..1`):**
  * `S2 < S4` → giữ nguyên.
  * `S4 < S3` → giữ nguyên.
  * Kết thúc lượt 3: `[S2(09:15), S4(10:45), S3(14:00), S1(19:30), S5(21:50)]`, `swapped = False` → **dừng sớm**.

**Vì sao lượt 3 không đổi chỗ mà vẫn phải chạy?**\
Ở cuối lượt 2, thuật toán có thực hiện đổi chỗ (`S3` với `S4`) nên nó **chưa thể chắc chắn** danh sách đã hoàn toàn có thứ tự hay chưa. Chỉ khi chạy thêm lượt 3 duyệt toàn bộ cặp còn lại mà **không có bất kỳ phép đổi chỗ nào** (`swapped = False`), thuật toán mới có đủ cơ sở khẳng định danh sách đã xếp xong và dừng lại.
# Phân tích và thiết kế: nhật ký quẹt thẻ Viettel Tower

Dữ liệu: `logs` là list các lượt `[mã thẻ, phút từ 00:00]`, xếp theo thời gian (cũ trước, mới sau). Gọi **n** là số lượt trong nhật ký, **k** là số lượt cần xem.

Tách hai lớp:
- `quet_the.py` — hàm nghiệp vụ, **không** `input()`/`print()`; dữ liệu sai thì `raise ValueError("<thông báo>")`.
- `main.py` — menu: đọc phím, gọi hàm nghiệp vụ, bắt `ValueError` và in `Lỗi: <thông báo>`.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem các lượt gần nhất | `k`: chuỗi, đổi sang `int` > 0 | k dòng `<i>. <HH:MM> \| <mã thẻ>`, mới nhất trước. VD k=3: `1. 13:30 \| VT4096`, `2. 12:05 \| VT3001`, `3. 12:00 \| VT1024` | Bẫy 3: `0`, `-2`, `abc`, `2.5`, rỗng → `Lỗi: Số lượt phải là số nguyên dương`. k > n (VD 20 với 9 lượt) → in tất cả 9 lượt, không lỗi |
| 2. Ghi lượt mới | mã thẻ: chuỗi (bỏ khoảng trắng, không phân biệt hoa thường); giờ: chuỗi `HH:MM` | `Đã ghi lượt VT5000 lúc 14:00. Tổng 9 lượt.` — lượt được thêm vào cuối | Bẫy 3: `VT12`, `AB1234` → `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`. Bẫy 1: `7:05`, `24:00`, `08:60`, `08-30` → `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`. Bẫy 2: `13:59` khi lượt cuối 14:00 → `Lỗi: Giờ quẹt không được sớm hơn lượt trước (14:00)`; `14:00` bằng lượt cuối → hợp lệ. Mọi trường hợp lỗi: nhật ký giữ nguyên |
| 3.1 Số lượt một thẻ | mã thẻ: chuỗi | `Thẻ VT1024 quẹt 3 lượt.` (thẻ không có trong nhật ký → `quẹt 0 lượt.`) | Mã sai dạng → `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`. Bẫy 4: 200.000 lượt chạy vài ms |
| 3.2 Giờ đông nhất | không | `Giờ đông nhất: 08:00-08:59 với 3 lượt.`; bằng nhau lấy giờ sớm hơn | Nhật ký rỗng → hàm trả `(None, 0)`, menu in `Nhật ký chưa có lượt quẹt nào.` Bẫy 4: 200.000 lượt vài ms |
| 4. Đo hiệu năng | không | Bảng `n \| đếm lượt một thẻ (ms) \| giờ đông nhất (ms)`, 3 dòng n = 20000, 40000, 80000, từ dòng 2 có `(xR)` = tỉ lệ so với n trước | — |
| 5. Thoát | không | `Đã lưu nhật ký. Tạm biệt!` rồi kết thúc | — |
| Menu chính, menu phụ | chuỗi lựa chọn | Gọi chức năng tương ứng | Bẫy 5: menu chính nhập `x`, `9`, rỗng → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; menu phụ nhập khác `1`/`2` → `Lựa chọn không hợp lệ.` Sau đó quay lại menu chính |

## 2. Luồng chương trình

```text
main():
    logs ← make_logs()                         # 8 lượt mẫu
    lặp mãi:
        show_menu()
        choice ← input("Chọn chức năng (1-5): ").strip()
        nếu choice = "5": in "Đã lưu nhật ký. Tạm biệt!"; thoát vòng lặp
        nếu choice ∉ {1,2,3,4}: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."; tiếp tục
        gọi chức năng tương ứng (bọc try/except để không dừng vì lỗi bất ngờ)

latest_menu(logs):
    k_text ← input("Số lượt cần xem: ")
    nếu k_text không phải toàn chữ số hoặc = 0: in lỗi số lượt; return
    với i, (thẻ, phút) trong latest(logs, k), đánh số từ 1: in "i. HH:MM | thẻ"

latest(logs, k):   duyệt index từ n-1 lùi về max(n-k, 0), chép từng lượt vào kết quả

add_menu(logs):
    card ← input("Mã thẻ: "); time_text ← input("Giờ quẹt (HH:MM): ")
    thử add_swipe(logs, card, time_text) → in "Đã ghi lượt ... Tổng ... lượt."
    bắt ValueError e → in "Lỗi: e"

add_swipe(logs, card, time_text):           # kiểm tra hết rồi mới ghi
    card ← normalize_card(card)              # VT + 4 chữ số, viết hoa
    phút ← parse_time(time_text)             # đúng 5 ký tự HH:MM, 0≤HH≤23, 0≤MM≤59
    nếu logs khác rỗng và phút < phút lượt cuối: raise lỗi "không được sớm hơn lượt trước (HH:MM)"
    logs.append([card, phút]); trả về lượt mới

search_menu(logs):
    in menu phụ; sub ← input("Chọn tra cứu: ")
    sub = "1": card ← normalize_card(input("Mã thẻ: ")); in "Thẻ X quẹt count_card lượt."
    sub = "2": (giờ, số) ← busiest_hour(logs); in "Giờ đông nhất: HH:00-HH:59 với số lượt."
    khác: in "Lựa chọn không hợp lệ."

count_card:   duyệt một lần, đếm lượt có mã trùng (mã cần tìm đã viết hoa)
busiest_hour: đếm[24] ← 0; với mỗi lượt: đếm[phút // 60] += 1
              chọn giờ có đếm lớn nhất, so sánh ">" nên bằng nhau giữ giờ sớm hơn

benchmark(sizes, number):
    với mỗi n: logs ← make_big_logs(n)  (ngoài phần đo)
               t1 ← timeit(count_card(logs,"VT1000"), number) / number × 1000
               t2 ← timeit(busiest_hour(logs), number) / number × 1000
    trả list (n, t1, t2); benchmark_menu in bảng và tỉ lệ t(n) / t(n trước)
```

## 3. Big-O

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| Xem k lượt (`latest`) | O(min(k, n)) | O(min(k, n)) | Chỉ duyệt ngược min(k, n) phần tử cuối nhờ truy cập theo chỉ số O(1); list kết quả có min(k, n) lượt (là output) |
| Ghi lượt (`add_swipe`) | O(1) (trung bình, khấu trừ) | O(1) | Kiểm tra mã/giờ trên chuỗi độ dài cố định, so với `logs[-1]` O(1), `append` khấu trừ O(1). Nhờ nhật ký luôn xếp theo thời gian nên chỉ cần so với lượt cuối |
| Đếm theo thẻ (`count_card`) | O(n) | O(1) | Phải xét mọi lượt một lần; chỉ giữ một biến đếm |
| Giờ đông nhất (`busiest_hour`) | O(n) (+24 bước chọn max, hằng số) | O(1) | Một lần duyệt cộng dồn vào list 24 bộ đếm; 24 không phụ thuộc n nên bộ nhớ phụ không tăng theo số lượt |

## 4. Số đo trên máy của bạn

Phiên bản Python, máy đo: **Python 3.13.18**, Linux, Intel Xeon 2.30 GHz; `timeit` với `number=10`, số in ra là ms cho **một** lần gọi. Chạy chức năng 4 ba lần liên tiếp:

| n | Đếm lượt một thẻ (ms) — lần 1 / 2 / 3 | Giờ đông nhất (ms) — lần 1 / 2 / 3 |
|---|---|---|
| 20.000 | 0.49 / 0.48 / 0.49 | 0.68 / 0.69 / 0.71 |
| 40.000 | 0.93 (x1.9) / 0.92 (x1.9) / 1.07 (x2.2) | 1.33 (x2.0) / 1.35 (x2.0) / 1.33 (x1.9) |
| 80.000 | 1.91 (x2.0) / 1.90 (x2.1) / 1.89 (x1.8) | 2.69 (x2.0) / 2.70 (x2.0) / 2.67 (x2.0) |

Bẫy 4 (200.000 lượt, kiểm tra trong `kiem_tra.py`): cả đếm và tìm giờ đông nhất xong trong khoảng 16 ms, rất xa giới hạn 3 giây.

Nhận xét:

- **n gấp đôi thì thời gian tăng khoảng x2** (dao động x1.8 – x2.2) cho cả hai thao tác. Điều này **khớp Big-O O(n)**: thời gian tỉ lệ thuận với số lượt. Nếu là O(n²) ta sẽ thấy khoảng x4, nếu O(1) thì gần x1.
- Giờ đông nhất chậm hơn đếm lượt khoảng 1,4 lần dù cùng O(n): mỗi lượt phải chia `minute // 60` và cập nhật một ô list, còn đếm thẻ chỉ so sánh chuỗi. Big-O bỏ qua hằng số này; nó chỉ cho biết tốc độ **tăng**.
- Với vài chục nghìn lượt mỗi ngày, một lần tra cứu chỉ mất cỡ 1–3 ms, nên **chưa cần nâng cấp máy chủ** vì lý do tra cứu; khi nhật ký dài gấp đôi, thời gian chỉ gấp đôi, có thể dự đoán được.
- **Vì sao không kết luận từ một lần chạy:** số đo bị nhiễu bởi các tiến trình khác, bộ nhớ đệm CPU, bộ thu gom rác của Python, thay đổi xung nhịp CPU… Ở lần 3, tỉ lệ đếm lượt nhảy x2.2 rồi x1.8 chỉ vì một số đo bị lệch (1.07 ms), dù xu hướng thật vẫn là x2. Vì vậy cần lặp nhiều lần (`timeit` với `number` > 1 rồi chia trung bình) và chạy cả phép đo nhiều lần, so xu hướng chung; khi cần chặt chẽ hơn có thể dùng `timeit.repeat` và lấy giá trị nhỏ nhất.

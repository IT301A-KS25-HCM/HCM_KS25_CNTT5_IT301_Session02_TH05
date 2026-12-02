"""Chương trình menu dòng lệnh nhật ký quẹt thẻ Viettel Tower. Chạy: python main.py"""
from quet_the import make_logs, to_text, latest, add_swipe, count_card, busiest_hour, benchmark, normalize_card

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def latest_menu(logs):
    """Chức năng 1: hỏi số lượt k (số nguyên dương), in k lượt gần nhất "<i>. <HH:MM> | <mã thẻ>"."""
    k_text = input("Số lượt cần xem: ").strip()
    # Chỉ nhận chuỗi toàn chữ số và > 0 (loại "0", "-3", "abc", "2.5", rỗng)
    if not (k_text.isdigit() and k_text.isascii()) or int(k_text) <= 0:
        print("Lỗi: Số lượt phải là số nguyên dương")
        return
    recent_logs = latest(logs, int(k_text))
    if not recent_logs:
        print("Nhật ký chưa có lượt quẹt nào.")
        return
    for index, (card, minute) in enumerate(recent_logs, start=1):
        print(f"{index}. {to_text(minute)} | {card}")


def add_menu(logs):
    """Chức năng 2: hỏi mã thẻ, giờ quẹt; in kết quả hoặc "Lỗi: <thông báo>"."""
    card = input("Mã thẻ: ")
    time_text = input("Giờ quẹt (HH:MM): ")
    try:
        new_log = add_swipe(logs, card, time_text)
    except ValueError as error:
        print(f"Lỗi: {error}")
        return
    print(f"Đã ghi lượt {new_log[0]} lúc {to_text(new_log[1])}. Tổng {len(logs)} lượt.")


def search_menu(logs):
    """Chức năng 3, menu phụ: 1 số lượt của một thẻ, 2 giờ đông nhất."""
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    choice = input("Chọn tra cứu: ").strip()
    if choice == "1":
        try:
            card = normalize_card(input("Mã thẻ: "))
        except ValueError as error:
            print(f"Lỗi: {error}")
            return
        print(f"Thẻ {card} quẹt {count_card(logs, card)} lượt.")
    elif choice == "2":
        hour, total = busiest_hour(logs)
        if hour is None:
            print("Nhật ký chưa có lượt quẹt nào.")
        else:
            print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {total} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian của hai thao tác với n = 20.000, 40.000, 80.000 và tỉ lệ so với n trước đó."""
    print("Đang đo, vui lòng chờ...")
    rows = benchmark(SIZES)
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    previous_row = None
    for size, count_ms, busiest_ms in rows:
        if previous_row is None:
            print(f"{size} | {count_ms:.2f} | {busiest_ms:.2f}")
        else:
            # Tỉ lệ so với n liền trước (n gấp đôi)
            count_ratio = count_ms / previous_row[1]
            busiest_ratio = busiest_ms / previous_row[2]
            print(f"{size} | {count_ms:.2f} (x{count_ratio:.1f}) | {busiest_ms:.2f} (x{busiest_ratio:.1f})")
        previous_row = (size, count_ms, busiest_ms)


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    logs = make_logs()
    actions = {
        "1": lambda: latest_menu(logs),
        "2": lambda: add_menu(logs),
        "3": lambda: search_menu(logs),
        "4": benchmark_menu,
    }
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            # Hết dữ liệu nhập (ví dụ Ctrl+D) thì thoát gọn
            choice = "5"
        if choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break
        if choice not in actions:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
            continue
        try:
            actions[choice]()
        except EOFError:
            print("Đã lưu nhật ký. Tạm biệt!")
            break
        except Exception as error:  # chốt chặn cuối: không để chương trình dừng vì lỗi bất ngờ
            print(f"Lỗi: {error}")


if __name__ == "__main__":
    main()

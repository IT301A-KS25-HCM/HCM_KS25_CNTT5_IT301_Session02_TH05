"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    message = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
    clean_text = str(text).strip()
    # Đúng 5 ký tự: 2 chữ số, dấu ":", 2 chữ số (loại "7:05", "08-30", "ab:cd", "")
    if len(clean_text) != 5 or clean_text[2] != ":":
        raise ValueError(message)
    hour_text, minute_text = clean_text[:2], clean_text[3:]
    if not (hour_text.isdigit() and minute_text.isdigit() and hour_text.isascii() and minute_text.isascii()):
        raise ValueError(message)
    hour, minute = int(hour_text), int(minute_text)
    # Giới hạn giờ 00-23, phút 00-59 (loại "24:00", "08:60")
    if hour > 23 or minute > 59:
        raise ValueError(message)
    return hour * 60 + minute


def normalize_card(card):
    """Chuẩn hóa mã thẻ (bỏ khoảng trắng, viết hoa) và kiểm tra dạng VT + 4 chữ số.
    Sai dạng báo ValueError("Mã thẻ phải gồm VT và 4 chữ số")."""
    clean_card = str(card).strip().upper()
    digits = clean_card[2:]
    if not (len(clean_card) == 6 and clean_card.startswith("VT")
            and digits.isdigit() and digits.isascii()):
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")
    return clean_card


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    result = []
    # Duyệt ngược từ cuối nhật ký, chỉ lấy tối đa k lượt -> O(k), không chép cả nhật ký
    for index in range(len(logs) - 1, max(len(logs) - k, 0) - 1, -1):
        result.append(logs[index][:])
    return result


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    # Kiểm tra hết dữ liệu trước rồi mới ghi, để lỗi thì nhật ký không đổi
    clean_card = normalize_card(card)
    minute = parse_time(time_text)
    if logs and minute < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")
    new_log = [clean_card, minute]
    logs.append(new_log)
    return new_log


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    # Mã trong nhật ký luôn được lưu dạng viết hoa (add_swipe chuẩn hóa), nên chỉ cần viết hoa mã cần tìm
    target_card = str(card).strip().upper()
    total = 0
    # Một lần duyệt toàn bộ nhật ký: O(n) thời gian, O(1) bộ nhớ phụ
    for log_card, _minute in logs:
        if log_card == target_card:
            total += 1
    return total


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    if not logs:
        return (None, 0)
    hour_counts = [0] * 24  # bộ nhớ phụ cố định 24 ô
    for _card, minute in logs:
        hour_counts[minute // 60] += 1
    best_hour = 0
    # So sánh ">" (không phải ">=") nên bằng nhau giữ giờ sớm hơn
    for hour in range(1, 24):
        if hour_counts[hour] > hour_counts[best_hour]:
            best_hour = hour
    return (best_hour, hour_counts[best_hour])


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    rows = []
    for size in sizes:
        big_logs = make_big_logs(size)  # tạo dữ liệu ngoài phần đo
        count_total = timeit.timeit(lambda: count_card(big_logs, "VT1000"), number=number)
        busiest_total = timeit.timeit(lambda: busiest_hour(big_logs), number=number)
        # Tổng giây cho number lần -> mili giây cho một lần gọi
        rows.append((size, count_total * 1000 / number, busiest_total * 1000 / number))
    return rows

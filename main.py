"""Chương trình menu dòng lệnh quầy đổi tiền Tết Vietcombank. Chạy: python main.py"""
from doi_tien import money, parse_amount, count_ways_v1, count_ways_v2, fewest_notes, benchmark

AMOUNTS = (500000, 1000000, 1500000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETCOMBANK HOÀN KIẾM - ĐỔI TIỀN MỚI =====")
    print("1. Phương án ít tờ nhất")
    print("2. Số cách đổi")
    print("3. Lịch sử đổi trong phiên")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def _format_notes(notes):
    """Định dạng danh sách (mệnh giá, số tờ) thành chuỗi dễ đọc."""
    return ", ".join(f"{count} tờ {money(denom)}" for denom, count in notes)


def _fewest_menu(history):
    """Chức năng 1: tìm phương án ít tờ nhất và lưu vào lịch sử phiên."""
    raw = input("Số tiền đổi (đồng): ")
    try:
        amount = parse_amount(raw)
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    notes = fewest_notes(amount)
    notes_text = _format_notes(notes)
    print(f"Đổi: {notes_text}")
    history.append((amount, notes_text))


def _ways_menu():
    """Chức năng 2: menu phụ chọn giải pháp đếm số cách đổi."""
    print("1. Giải pháp 1  2. Giải pháp 2")
    sub_choice = input("Chọn giải pháp: ").strip()
    if sub_choice not in ("1", "2"):
        print("Lựa chọn không hợp lệ.")
        return

    raw = input("Số tiền đổi (đồng): ")
    try:
        amount = parse_amount(raw)
    except ValueError as err:
        print(f"Lỗi: {err}")
        return

    ways = count_ways_v1(amount) if sub_choice == "1" else count_ways_v2(amount)
    print(f"Có {ways} cách đổi {money(amount)}.")


def _history_menu(history):
    """Chức năng 3: in lịch sử các lượt đổi trong phiên."""
    if not history:
        print("Chưa có lượt đổi nào.")
        return
    for idx, (amount, notes_text) in enumerate(history, start=1):
        print(f"{idx}. Đã đổi: {money(amount)} ({notes_text})")


def _benchmark_menu():
    """Chức năng 4: đo so sánh hai giải pháp với 500.000đ, 1.000.000đ, 1.500.000đ."""
    rows = benchmark(AMOUNTS)
    print("số tiền | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for amount, ms_v1, ms_v2 in rows:
        print(f"{money(amount)} | {ms_v1:.1f} | {ms_v2:.2f}")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    history = []
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            _fewest_menu(history)
        elif choice == "2":
            _ways_menu()
        elif choice == "3":
            _history_menu(history)
        elif choice == "4":
            _benchmark_menu()
        elif choice == "5":
            print("Chúc mừng năm mới! Hẹn gặp lại.")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()

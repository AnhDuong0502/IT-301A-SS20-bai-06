from nang_hang import make_waitlist, add_passenger, priority_list, upgrade


def show_menu():
    print()
    print("===== VIETNAM AIRLINES - CHỜ NÂNG HẠNG VN220 =====")
    print("1. Xem danh sách ưu tiên")
    print("2. Thêm hành khách chờ")
    print("3. Cấp ghế Thương gia")
    print("4. Thoát")


def show_rows(rows):
    for k, (code, name, tier, points, time) in enumerate(rows, 1):
        print("%d. %s %s | %s | %d điểm | %s" % (k, code, name, tier, points, time))


def main():
    waitlist = make_waitlist()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-4): ").strip()
        if choice == "1":
            if not waitlist:
                print("Danh sách chờ đang trống")
            else:
                show_rows(priority_list(waitlist))
        elif choice == "2":
            code = input("Mã hành khách: ")
            name = input("Tên: ")
            tier_text = input("Hạng thẻ: ")
            points_text = input("Điểm tích lũy: ")
            time_text = input("Giờ check-in (HH:MM): ")
            try:
                added = add_passenger(waitlist, code, name, tier_text, points_text, time_text)
                print(f"Đã thêm {added}")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "3":
            seats_text = input("Số ghế trống: ")
            try:
                chosen = upgrade(waitlist, seats_text)
                print("Được nâng hạng:")
                show_rows(chosen)
                print(f"Còn {len(waitlist)} hành khách chờ")
            except ValueError as error:
                print(f"Lỗi: {error}")
        elif choice == "4":
            print("Tạm biệt!")
            return
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()

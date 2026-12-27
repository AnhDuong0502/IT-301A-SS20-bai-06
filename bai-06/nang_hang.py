TIERS = ("Bạch kim", "Vàng", "Titan", "Bạc", "Thường")
TIER_RANK = {name: k for k, name in enumerate(TIERS)}
TIER_LOOKUP = {name.lower(): name for name in TIERS}


def make_waitlist():
    return [("VN1001", "An", "Bạc", 52000, "06:40"), ("VN1002", "Bình", "Vàng", 88000, "06:55"),
            ("VN1003", "Chi", "Bạch kim", 150000, "07:20"), ("VN1004", "Dũng", "Vàng", 88000, "06:30"),
            ("VN1005", "Giang", "Titan", 61000, "06:10"), ("VN1006", "Hà", "Thường", 0, "06:05"),
            ("VN1007", "Khánh", "Vàng", 120000, "07:05")]


def check_tier(text):
    normalized = " ".join(text.split()).lower()
    if normalized not in TIER_LOOKUP:
        raise ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")
    return TIER_LOOKUP[normalized]


def add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    clean_code = code.strip().upper()
    if not (len(clean_code) == 6 and clean_code[:2] == "VN" and clean_code[2:].isascii() and clean_code[2:].isdigit()):
        raise ValueError("Mã hành khách phải có dạng VN và 4 chữ số")
    if any(row[0] == clean_code for row in waitlist):
        raise ValueError(f"Hành khách đã trong danh sách chờ: {clean_code}")
    clean_name = name.strip()
    if not clean_name:
        raise ValueError("Tên hành khách không được để trống")
    clean_tier = check_tier(tier_text)
    raw_points = points_text.strip()
    if not (raw_points and raw_points.isascii() and raw_points.isdigit() and 0 <= int(raw_points) <= 10000000):
        raise ValueError("Điểm tích lũy phải là số nguyên từ 0 đến 10000000")
    clean_time = time_text.strip()
    if not (len(clean_time) == 5 and clean_time[2] == ":" and clean_time[:2].isascii() and clean_time[:2].isdigit() and clean_time[3:].isascii() and clean_time[3:].isdigit()):
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    hour = int(clean_time[:2])
    minute = int(clean_time[3:])
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ check-in phải có dạng HH:MM")
    waitlist.append((clean_code, clean_name, clean_tier, int(raw_points), clean_time))
    return clean_code


def priority_list(waitlist):
    return sorted(waitlist, key=lambda r: (TIER_RANK[r[2]], -r[3], r[4], r[0]))


def upgrade(waitlist, seats_text):
    if not waitlist:
        raise ValueError("Danh sách chờ đang trống")
    raw = seats_text.strip()
    total = len(waitlist)
    if not (raw and raw.isascii() and raw.isdigit() and 1 <= int(raw) <= total):
        raise ValueError(f"Số ghế phải từ 1 đến {total}")
    seats = int(raw)
    chosen = priority_list(waitlist)[:seats]
    chosen_codes = {row[0] for row in chosen}
    waitlist[:] = [row for row in waitlist if row[0] not in chosen_codes]
    return chosen

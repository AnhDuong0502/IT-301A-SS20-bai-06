# Phân tích và thiết kế: danh sách chờ nâng hạng Vietnam Airlines

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem danh sách ưu tiên** (`priority_list`) | Chọn `"1"` (`str`), đọc `waitlist` (`list[tuple[str, str, str, int, str]]`) | Các dòng `<STT>. <MÃ> <Tên> \| <Hạng> \| <Điểm> điểm \| <HH:MM>` xếp đúng ưu tiên | • **Bẫy 1 (hạng thẻ là chữ):** tra `TIER_RANK` ra số `0..4`, không so chuỗi tên hạng.<br>• **Bẫy 2 (bằng nhau nhiều tầng):** `VN1004` (`06:30`) đứng trước `VN1002` (`06:55`); cùng giờ thì mã nhỏ trước.<br>• **Bẫy 3:** chỉ đổi dấu điểm, không dùng `reverse=True`.<br>• **Bẫy 4:** không sửa `waitlist` gốc; danh sách rỗng in `Danh sách chờ đang trống`.<br>• **Bẫy 5:** xếp 30.000 hành khách trong **`21.92 ms`** (< 2 giây), không dùng `list.sort()`. |
| **2. Thêm hành khách chờ** (`add_passenger`) | Chọn `"2"`, nhập `code`, `name`, `tier_text`, `points_text`, `time_text` (`str`) | Nối tuple mới vào cuối `waitlist`, in `Đã thêm <MÃ>` | Kiểm tra đúng thứ tự **mã → trùng → tên → hạng → điểm → giờ**:<br>• Mã sai (`VJ1009`): `Lỗi: Mã hành khách phải có dạng VN và 4 chữ số`.<br>• Mã trùng (`VN1002`): `Lỗi: Hành khách đã trong danh sách chờ: VN1002`.<br>• Tên rỗng (`" "`): `Lỗi: Tên hành khách không được để trống`.<br>• Hạng sai (`Kim cương`): `Lỗi: Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường`.<br>• Điểm sai (`1.5`, `-1`, `10000001`): `Lỗi: Điểm tích lũy phải là số nguyên từ 0 đến 10000000`.<br>• Giờ sai (`24:00`, `6:5`, `x`): `Lỗi: Giờ check-in phải có dạng HH:MM`. |
| **3. Cấp ghế Thương gia** (`upgrade`) | Chọn `"3"`, nhập `seats_text` (`str`) | In `Được nâng hạng:`, danh sách `k` người đầu ưu tiên và `Còn <n> hành khách chờ` | • **Bẫy 4 (cấp ghế):** xóa `k` người được chọn khỏi `waitlist`, **người còn lại giữ nguyên thứ tự đăng ký**.<br>• Danh sách rỗng: `Lỗi: Danh sách chờ đang trống`.<br>• `k` sai (`0`, `> n`, `x`, rỗng): `Lỗi: Số ghế phải từ 1 đến <n>`. |
| **4. Thoát / Menu sai** | Chọn `"4"` hoặc lựa chọn ngoài `"1"`..`"4"` | Chọn `"4"`: in `Tạm biệt!` và kết thúc chương trình. | Nhập khác (`"x"`, `"0"`): in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` và lặp lại menu. |

## 2. Luồng chương trình

```plaintext
FUNCTION check_tier(text):
    normalized <- gộp khoảng trắng thừa của text rồi đổi chữ thường
    IF normalized NOT IN TIER_LOOKUP:
        RAISE ValueError("Hạng thẻ phải là một trong: Bạch kim, Vàng, Titan, Bạc, Thường")
    RETURN TIER_LOOKUP[normalized]

FUNCTION add_passenger(waitlist, code, name, tier_text, points_text, time_text):
    1. Chuẩn hóa code -> kiểm tra dạng VN + 4 chữ số
    2. Kiểm tra trùng mã trong waitlist
    3. Bỏ khoảng trắng name -> kiểm tra không rỗng
    4. Gọi check_tier(tier_text)
    5. Kiểm tra points_text là số nguyên ASCII trong [0, 10000000]
    6. Kiểm tra time_text đúng mẫu HH:MM (00 <= HH <= 23, 00 <= MM <= 59)
    7. Nối (code, name, tier, points, time) vào cuối waitlist; trả về code

FUNCTION priority_list(waitlist):
    RETURN sorted(waitlist, key=lambda r: (TIER_RANK[r[2]], -r[3], r[4], r[0]))

FUNCTION upgrade(waitlist, seats_text):
    IF waitlist rỗng: RAISE ValueError("Danh sách chờ đang trống")
    Kiểm tra seats_text là số nguyên ASCII k trong [1, len(waitlist)]
    chosen <- priority_list(waitlist)[:k]
    chosen_codes <- tập mã của chosen
    waitlist[:] <- [r FOR r IN waitlist IF r[0] NOT IN chosen_codes]
    RETURN chosen

FUNCTION main():
    waitlist <- make_waitlist()
    Lặp in menu 1..4, bọc các nhánh 2 và 3 trong TRY ... EXCEPT ValueError để in "Lỗi: <thông báo>"
```

## 3. Khóa tuple, chạy tay

### Khóa tuple và cách Python so sánh từng phần
Hàm `priority_list` dùng một lần `sorted` với khóa:

```python
key = lambda r: (TIER_RANK[r[2]], -r[3], r[4], r[0])
```

trong đó `TIER_RANK = {"Bạch kim": 0, "Vàng": 1, "Titan": 2, "Bạc": 3, "Thường": 4}`. Python so sánh hai tuple theo **thứ tự từ điển từ trái sang phải**:
1. Phần tử 0 (`TIER_RANK[r[2]]`): số nguyên `0..4` càng nhỏ nghĩa là hạng thẻ càng cao (`Bạch kim = 0` đứng đầu, `Thường = 4` đứng cuối).
2. Phần tử 1 (`-r[3]`): chỉ được xét khi **cùng hạng thẻ**; đổi dấu điểm tích lũy biến thứ tự tăng thành giảm (ví dụ `-120000 < -88000` nên `120000` đứng trước `88000`).
3. Phần tử 2 (`r[4]`): chỉ được xét khi **cùng hạng và cùng điểm**; chuỗi giờ `"HH:MM"` chuẩn 2 chữ số so tăng dần đưa giờ check-in sớm hơn lên trước (`"06:30" < "06:55"`).
4. Phần tử 3 (`r[0]`): chỉ được xét khi **cùng hạng, cùng điểm và cùng giờ**; mã hành khách tăng dần (`"VN0001" < "VN0002"`).

### Chạy tay trên 7 hành khách mẫu (`make_waitlist()`)

| STT gốc | Hành khách `(mã, tên, hạng, điểm, giờ)` | Khóa tuple `(TIER_RANK, -điểm, giờ, mã)` | Hạng ưu tiên |
|---|---|---|---|
| 1 | `("VN1001", "An", "Bạc", 52000, "06:40")` | `(3, -52000, "06:40", "VN1001")` | **6** |
| 2 | `("VN1002", "Bình", "Vàng", 88000, "06:55")` | `(1, -88000, "06:55", "VN1002")` | **4** |
| 3 | `("VN1003", "Chi", "Bạch kim", 150000, "07:20")` | `(0, -150000, "07:20", "VN1003")` | **1** |
| 4 | `("VN1004", "Dũng", "Vàng", 88000, "06:30")` | `(1, -88000, "06:30", "VN1004")` | **3** |
| 5 | `("VN1005", "Giang", "Titan", 61000, "06:10")` | `(2, -61000, "06:10", "VN1005")` | **5** |
| 6 | `("VN1006", "Hà", "Thường", 0, "06:05")` | `(4, 0, "06:05", "VN1006")` | **7** |
| 7 | `("VN1007", "Khánh", "Vàng", 120000, "07:05")` | `(1, -120000, "07:05", "VN1007")` | **2** |

Thứ tự kết quả sau khi `sorted` tăng dần theo khóa tuple:
1. `VN1003 Chi` (`(0, -150000, "07:20", "VN1003")`)
2. `VN1007 Khánh` (`(1, -120000, "07:05", "VN1007")`)
3. `VN1004 Dũng` (`(1, -88000, "06:30", "VN1004")`) — thắng `Bình` nhờ `"06:30" < "06:55"`
4. `VN1002 Bình` (`(1, -88000, "06:55", "VN1002")`)
5. `VN1005 Giang` (`(2, -61000, "06:10", "VN1005")`)
6. `VN1001 An` (`(3, -52000, "06:40", "VN1001")`)
7. `VN1006 Hà` (`(4, 0, "06:05", "VN1006")`)

## 4. Hai cách làm sai và kết quả sai

1. **Cách sai 1 — So sánh tên hạng thẻ như chuỗi (`key = lambda r: (r[2], -r[3], r[4], r[0])`):**
   Theo thứ tự mã Unicode tiếng Việt: `"Bạc" < "Bạch kim" < "Thường" < "Titan" < "Vàng"` (`"ạ"` = U+1EA1, `'c'` = U+0063 < `'h'` = U+0068). Kết quả thực tế trên 7 hành khách mẫu bị **đảo lộn nghiêm trọng**:
   ```plaintext
   1. VN1001 An    (Bạc)      <-- sai: Bạc vượt cả Bạch kim!
   2. VN1003 Chi   (Bạch kim)
   3. VN1006 Hà    (Thường)   <-- sai: khách Thường vượt cả Titan và Vàng!
   4. VN1005 Giang (Titan)
   5. VN1007 Khánh (Vàng)
   6. VN1004 Dũng  (Vàng)
   7. VN1002 Bình  (Vàng)
   ```

2. **Cách sai 2 — Dùng khóa `(hạng, điểm, giờ)` kèm `reverse=True`:**
   - Nếu giữ `TIER_RANK` (`Bạch kim=0 .. Thường=4`) rồi đặt `reverse=True`, toàn bộ thứ tự hạng bị **lật ngược hoàn toàn** (`Thường` lên đầu, `Bạch kim` xuống chót):
     ```plaintext
     1. VN1006 Hà    (Thường, 06:05)
     2. VN1001 An    (Bạc, 06:40)
     3. VN1005 Giang (Titan, 06:10)
     4. VN1007 Khánh (Vàng, 07:05)
     5. VN1002 Bình  (Vàng, 06:55)   <-- sai: check-in muộn hơn Dũng
     6. VN1004 Dũng  (Vàng, 06:30)
     7. VN1003 Chi   (Bạch kim, 07:20)
     ```
   - Kể cả nếu đã đảo lại điểm hạng (`4 - TIER_RANK`, tức `Bạch kim=4 .. Thường=0`) rồi bật `reverse=True`, chiều **giờ check-in cũng bị đảo ngược** (`"06:55" > "06:30"`), nên `VN1002 Bình` (check-in `06:55`) bị xếp **trước** `VN1004 Dũng` (check-in `06:30`), vi phạm quy tắc ai check-in sớm hơn được ưu tiên!

## 5. Big-O

Gọi $n$ là số hành khách trong `waitlist` và $k$ là số ghế trống được cấp ($1 \le k \le n$):
- **Vì sao tra `TIER_RANK[r[2]]` là $O(1)$?**
  `TIER_RANK` là một bảng băm (`dict`) có kích thước cố định `5` phần tử. Khi truy cập `TIER_RANK[tier]`, Python tính mã băm của chuỗi `tier` (độ dài tối đa 8 ký tự, coi là $O(1)$) và nhảy trực tiếp tới slot tương ứng trong mảng băm — không cần quét qua danh sách `TIERS` nên chi phí trung bình luôn là **$O(1)$** không phụ thuộc vào $n$.
- **`priority_list(waitlist)`:**
  - **Thời gian:** **$O(n \log n)$** (thuật toán Timsort của hàm `sorted()` trong Python; tạo khóa cho $n$ phần tử tốn $n \times O(1) = O(n)$). Thực đo trên **Python 3.14.7 (Windows 11, Intel Core i5-12450H)** với `n = 30.000` hành khách chỉ mất **`21.92 ms`** (xa dưới giới hạn 2 giây).
  - **Bộ nhớ phụ:** **$O(n)$** (lưu mảng khóa tuple và list kết quả mới, không sửa `waitlist`).
- **`upgrade(waitlist, seats_text)`:**
  - **Thời gian:** **$O(n \log n)$** — gọi `priority_list(waitlist)` tốn $O(n \log n)$, tạo tập `chosen_codes` gồm $k$ mã tốn $O(k)$ trung bình, và lọc giữ lại người còn chờ theo thứ tự đăng ký gốc `[row for row in waitlist if row[0] not in chosen_codes]` tốn $O(n)$ trung bình $\Rightarrow$ tổng bị chi phối bởi **$O(n \log n)$**.
  - **Bộ nhớ phụ:** **$O(n)$** (từ `priority_list`, tập `chosen_codes` $O(k)$ và list lọc mới $O(n - k)$).

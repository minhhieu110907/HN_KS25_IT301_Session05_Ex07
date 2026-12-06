# Phân tích và thiết kế: đổi tiền Tết Vietcombank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Phương án ít tờ nhất)** | `raw` (`str` số tiền đổi: bội của `10.000`, từ `10.000` đến `3.000.000`). | `Đổi: <k> tờ <mệnh giá>, ...` (bỏ mệnh giá `0` tờ, lưu vào lịch sử phiên). | Sai định dạng, không phải bội `10.000`, hoặc ngoài `[10.000, 3.000.000]`: `Lỗi: Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ` |
| **2 (Số cách đổi)** | `sub_choice` (`str`: `"1"` hoặc `"2"`), `raw` (`str` số tiền đổi hợp lệ). | `Có <k> cách đổi <tiền>.` (ví dụ `10.000đ` $\rightarrow$ `1`, `20.000đ` $\rightarrow$ `2`, `30.000đ` $\rightarrow$ `2`, `500.000đ` $\rightarrow$ `451`, `3.000.000đ` $\rightarrow$ `393119`). | - Menu phụ sai (`!= "1", "2"`): `Lựa chọn không hợp lệ.`<br>- Số tiền sai: `Lỗi: Số tiền phải là bội của 10.000đ, từ 10.000đ đến 3.000.000đ` |
| **3 (Lịch sử đổi trong phiên)** | Không cần nhập thêm. | Từng dòng: `<stt>. Đã đổi: <tiền> (<chi tiết tờ>)`. | Chưa có lượt đổi nào: `Chưa có lượt đổi nào.` |
| **4 (Đo so sánh hai giải pháp)** | Không cần nhập thêm. | Bảng 3 dòng ứng với `500.000đ`, `1.000.000đ`, `1.500.000đ`: `số tiền \| giải pháp 1 (ms) \| giải pháp 2 (ms)`. | Không có bẫy nhập liệu. |
| **5 (Thoát) & Menu chính** | `choice` (`str`: `"1"`..`"5"`). | Chọn `"5"`: `Chúc mừng năm mới! Hẹn gặp lại.` và thoát. | Nhập ngoài `"1"`..`"5"`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo danh sách `history = []`.
2. Vào vòng lặp `while True`:
   - Gọi `show_menu()` in menu 5 chức năng.
   - Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - `choice == "1"`: gọi `_fewest_menu(history)` $\rightarrow$ `parse_amount(...)`, `fewest_notes(...)`, in kết quả và thêm vào `history`.
   - `choice == "2"`: gọi `_ways_menu()` $\rightarrow$ chọn giải pháp `1` hoặc `2`, `parse_amount(...)`, gọi `count_ways_v1` hoặc `count_ways_v2` và in số cách đổi.
   - `choice == "3"`: gọi `_history_menu(history)` $\rightarrow$ in lịch sử hoặc `Chưa có lượt đổi nào.`.
   - `choice == "4"`: gọi `_benchmark_menu()` $\rightarrow$ đo `benchmark((500000, 1000000, 1500000))` và in bảng.
   - `choice == "5"`: in `Chúc mừng năm mới! Hẹn gặp lại.` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp đếm số cách đổi

### Giải pháp 1 (đệ quy thuần; cây lời gọi với 50.000đ)

- **Ý tưởng**: Xét mệnh giá `DENOMS[i]` (từ lớn đến nhỏ: `500k, 200k, 100k, 50k, 20k, 10k`). Tại mỗi bước `(amount, i)`, tổng số cách đổi là tổng của hai nhánh độc lập:
  1. Dùng thêm 1 tờ `DENOMS[i]`: tiếp tục đổi `amount - DENOMS[i]` với cùng chỉ số `i`.
  2. Bỏ qua mệnh giá `DENOMS[i]`: giữ nguyên `amount`, chuyển sang `i + 1`.
  - Cơ sở: `amount == 0` trả về `1`; `amount < 0` hoặc `i >= len(DENOMS)` trả về `0`. Vì chỉ đi theo thứ tự `i` tăng dần, thứ tự đưa tờ không tạo cách mới (`20k + 10k` và `10k + 20k` chỉ đếm 1 lần).
- **Cây lời gọi với `50.000đ`** (bỏ qua các nhánh `i < 3` có `amount - DENOMS[i] < 0` trả `0` ngay; chỉ số `3 -> 50k`, `4 -> 20k`, `5 -> 10k`):

```text
(50k, 3)
├── (0, 3) -> 1                                     [1 tờ 50k]
└── (50k, 4)
    ├── (30k, 4)
    │   ├── (10k, 4)
    │   │   ├── (-10k, 4) -> 0
    │   │   └── (10k, 5) -> (0, 5) -> 1              [2 tờ 20k + 1 tờ 10k]
    │   └── (30k, 5) -> (20k, 5) -> (10k, 5) -> 1   [1 tờ 20k + 3 tờ 10k]
    └── (50k, 5) -> ... -> (10k, 5) -> (0, 5) -> 1  [5 tờ 10k]
Tổng cộng: 1 + 1 + 1 + 1 = 4 cách.
```

- **Mã giả**:

```text
HÀM count_ways_v1(amount, i = 0):
    NẾU amount == 0: TRẢ VỀ 1
    NẾU amount < 0 HOẶC i >= số mệnh giá: TRẢ VỀ 0
    TRẢ VỀ count_ways_v1(amount - DENOMS[i], i) + count_ways_v1(amount, i + 1)
```

- **Vì sao giải pháp 1 chậm**: Với số tiền lớn (như `1.500.000đ` hay `3.000.000đ`), cây đệ quy phân nhánh nhị phân theo cả chiều sâu và chiều rộng, dẫn đến **cùng một bài toán con `(amount, i)` bị tính lặp đi lặp lại rất nhiều lần** qua nhiều nhánh khác nhau (ví dụ `(20000, 4)`, `(10000, 5)` bị gọi lại hàng nghìn đến hàng triệu lần).

### Giải pháp 2 (quy hoạch động 1 chiều bottom-up)

- **Ý tưởng**: Vì mọi số tiền hợp lệ đều là bội của `10.000đ`, quy đổi `target = amount // 10000` (tối đa chỉ `300` với `3.000.000đ`). Dùng mảng `dp` kích thước `target + 1`, trong đó `dp[s]` lưu số cách đổi số tiền `s * 10000`. Khởi tạo `dp[0] = 1`. Duyệt từng mệnh giá `denom` trong `DENOMS[i:]` (bên ngoài) rồi cập nhật `dp[s] += dp[s - denom // 10000]` (bên trong, `s` tăng dần). Duyệt mệnh giá ở vòng ngoài đảm bảo mỗi tổ hợp số tờ chỉ được đếm đúng 1 lần (không trùng hoán vị), không dùng đệ quy và mỗi trạng thái tính đúng 1 lần.
- **Mã giả**:

```text
HÀM count_ways_v2(amount, i = 0):
    NẾU amount == 0: TRẢ VỀ 1
    NẾU amount < 0 HOẶC i >= số mệnh giá HOẶC amount % 10000 != 0: TRẢ VỀ 0
    target = amount // 10000
    dp = mảng [0] * (target + 1); dp[0] = 1
    VỚI MỖI denom TRONG DENOMS[i:]:
        step = denom // 10000
        VỚI s TỪ step ĐẾN target:
            dp[s] += dp[s - step]
    TRẢ VỀ dp[target]
```

## 4. So sánh

Đặt $M = \text{amount} / 10.000$ ($M \le 300$) và $K = 6$ (số mệnh giá).

| Tiêu chí | Giải pháp 1 (`count_ways_v1`) | Giải pháp 2 (`count_ways_v2`) |
|---|---|---|
| Tốc độ (số đo) | Bùng nổ theo số lần trừ (`~86.9 ms` ở `1.500.000đ`, tăng vọt nhiều giây ở `3.000.000đ`). | $O(K \cdot M)$ — tối đa ~1.800 phép cộng cho `3.000.000đ` (**0.03 ms** ở `1.500.000đ`, tức nhanh hơn gần **3.000 lần**). |
| Bộ nhớ phụ | $O(M)$ cho ngăn xếp lời gọi đệ quy (tối đa $\approx M + K$ khung). | $O(M)$ cho mảng `dp` gồm `target + 1` số nguyên (chỉ 301 phần tử cho `3.000.000đ`). |
| Độ sâu đệ quy | Tối đa $\approx M + K \approx 306$ khung (dưới ngưỡng 1000 nhưng nếu số tiền lớn hơn sẽ gặp `RecursionError`). | **0** (không dùng đệ quy, không bao giờ gặp `RecursionError`). |
| Độ dễ đọc | Rất ngắn gọn, diễn đạt trực tiếp định nghĩa "chọn hoặc bỏ". | Rất ngắn gọn, quen thuộc với mẫu quy hoạch động đổi tiền kinh điển. |
| Phù hợp quầy đổi tiền | **Không phù hợp**: khách đổi `3.000.000đ` phải chờ lâu, nghẽn giao dịch giờ cao điểm Tết. | **Rất phù hợp**: phản hồi tức thì dưới 1 mili-giây cho mọi mức tiền tới `3.000.000đ`. |

Phiên bản Python, máy đo: Python 3.14.2 (AMD64, Windows), đo qua `doi_tien.benchmark((500000, 1000000, 1500000), number=3)`:

| Số tiền | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 500.000đ | 0.69 | 0.010 |
| 1.000.000đ | 12.20 | 0.019 |
| 1.500.000đ | 86.91 | 0.027 |

**Lựa chọn và lý do:** Chọn **Giải pháp 2 (`count_ways_v2`)** cho quầy đổi tiền Vietcombank. Giải pháp 1 có thời gian tăng theo cấp số nhân khi số tiền tăng (`0.69 ms` $\rightarrow$ `12.20 ms` $\rightarrow$ `86.91 ms`), trong khi Giải pháp 2 tăng tuyến tính cực nhỏ (`0.010 ms` $\rightarrow$ `0.019 ms` $\rightarrow$ `0.027 ms`), xử lý `3.000.000đ` (`393.119` cách) chỉ trong vài chục micro-giây và không phụ thuộc độ sâu đệ quy.

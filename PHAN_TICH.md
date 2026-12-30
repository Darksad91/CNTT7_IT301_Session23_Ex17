# Phân tích và thiết kế: đếm bước của ba cách tìm mã lặp

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `dup_pairs` | `codes`: `list` | `(bool, int)` — có lặp hay không và số phép so cặp `(i, j)` | Bẫy 1: tính cả bước tìm thấy (`["A1","B2","A1","C3"]` → `(True, 2)`); Bẫy 2: `[]` và `["A1"]` → `(False, 0)` |
| `dup_sorted` | `codes`: `list` | `(bool, int)` — có lặp hay không và số phép so cặp kề sau khi xếp bản sao | Bẫy 1: đếm cả bước khớp kề; Bẫy 2: `[]` và `["A1"]` → `(False, 0)`; Bẫy 5: 200.000 mã xong dưới 2 giây |
| `dup_set` | `codes`: `list` | `(bool, int)` — có lặp hay không và số lần tra `set` | Bẫy 1: `["A1","B2","A1","C3"]` → `(True, 3)`; Bẫy 2: `[]` → `(False, 0)`, `["A1"]` → `(False, 1)`; Bẫy 5: 200.000 mã dưới 2 giây |
| `steps_table` | `func`: `callable`, `sizes`: `list[int]` | `list[(int, int)]` gồm `(n, số bước)` trên `list(range(n))` | `sizes = []` → `[]` |
| `step_ratios` | `rows`: `list[(int, int)]` | `list[float]` tỉ lệ `bước[i] / bước[i-1]` | Bẫy 3: `bước[i-1] == 0` thì bỏ qua tỉ lệ đó (`[(1,0),(2,1),(4,6)]` → `[6.0]`); ít hơn 2 dòng → `[]` |
| `guess` | `ratio`: `float` | `"O(1) hoặc O(log n)"` (`< 1.5`), `"O(n) hoặc O(n log n)"` (`1.5..3`), `"O(n²)"` (`>= 3`) | Phân đúng các giá trị sát biên như `1.49`, `1.5`, `2.99`, `3.0` |
| `verdict` | `name`: `str`, `func`: `callable`, `sizes`: `list[int]` | Chuỗi nhận định gồm số bước, tỉ lệ cuối (`.2f`) và độ phức tạp | Bẫy 4: chỉ có 1 kích thước (hoặc không có tỉ lệ) → `"<name>: <steps> bước → chưa đủ số liệu"` |

## 2. Công thức số bước và bảng tính tay

Trên trường hợp xấu nhất `list(range(n))` (không có mã lặp):
- `dup_pairs`: so mọi cặp $i < j$ nên số bước là $\dfrac{n(n - 1)}{2}$.
- `dup_sorted`: xếp xong có $n$ phần tử, so các cặp kề nhau $(0,1), \dots, (n-2, n-1)$ nên số bước là $\max(n - 1, 0)$.
- `dup_set`: mỗi phần tử tra tập hợp 1 lần nên số bước là $n$.

| n | dup_pairs | dup_sorted | dup_set |
|---|---|---|---|
| 4 | `4 * 3 / 2 = 6` | `4 - 1 = 3` | `4` |
| 8 | `8 * 7 / 2 = 28` | `8 - 1 = 7` | `8` |
| 16 | `16 * 15 / 2 = 120` | `16 - 1 = 15` | `16` |

## 3. Giải thuật dup_sorted và lưu đồ

**Các bước:**
1. Tạo bản sao đã sắp xếp `ordered = sorted(codes)` (**bước này không được bộ đếm tính**).
2. Đặt `steps = 0`.
3. Duyệt `i` từ `0` đến `len(ordered) - 2`:
   - Tăng `steps` thêm `1`.
   - Nếu `ordered[i] == ordered[i + 1]`, trả ngay `(True, steps)`.
4. Hết vòng lặp không thấy cặp bằng nhau thì trả `(False, steps)`.

```mermaid
flowchart TD
    A["Bắt đầu: ordered = sorted(codes) (không đếm bước), steps = 0, i = 0"] --> B{"i < len(ordered) - 1?"}
    B -- Không --> E["Trả về (False, steps)"]
    B -- Có --> C["steps += 1; so ordered[i] == ordered[i+1]"]
    C --> D{"Bằng nhau?"}
    D -- Có --> F["Trả về (True, steps)"]
    D -- Không --> G["i += 1"]
    G --> B
```

## 4. Bộ dữ liệu thử

| Đầu vào / trường hợp | Mong đợi | dup_pairs (thật) | dup_sorted (thật) | dup_set (thật) |
|---|---|---|---|---|
| `[]` (Bẫy 2: rỗng) | `(False, 0)` cả 3 hàm | `(False, 0)` | `(False, 0)` | `(False, 0)` |
| `["A1"]` (Bẫy 2: 1 mã) | `(False, 0)`, `(False, 0)`, `(False, 1)` | `(False, 0)` | `(False, 0)` | `(False, 1)` |
| `["A1", "B2", "A1", "C3"]` (Bẫy 1) | `(True, 2)`, `(True, 1)`, `(True, 3)` | `(True, 2)` | `(True, 1)` | `(True, 3)` |
| `["A1", "B2", "C3"]` (không lặp) | `(False, 3)`, `(False, 2)`, `(False, 3)` | `(False, 3)` | `(False, 2)` | `(False, 3)` |
| `[7, 7, 1, 2]` (trùng ngay đầu) | `(True, 1)`, `(True, 3)`, `(True, 2)` | `(True, 1)` | `(True, 3)` | `(True, 2)` |
| `list(range(200_000))` (Bẫy 5: < 2s) | `dup_sorted: (False, 199999)`, `dup_set: (False, 200000)` | *(bỏ qua vì $O(n^2)$)* | `(False, 199999)` | `(False, 200000)` |
| `step_ratios([(1,0),(2,1),(4,6)])` (Bẫy 3) | `[6.0]` | Kết quả thật: `[6.0]` | — | — |
| `verdict("tập hợp", dup_set, [1000])` (Bẫy 4) | `"tập hợp: 1000 bước → chưa đủ số liệu"` | Kết quả thật khớp 100% | — | — |

## 5. Nghiên cứu mở rộng (phiên bản Python: 3.15.2, máy đo: Windows 10 x64, CPU Intel Core Family 6 Model 78 Stepping 3)

Đo bằng `timeit` trong `nghien_cuu.py` trên `list(range(n))` (dữ liệu tạo ngoài phần bấm giờ, lấy `min`):

| Hàm | Bước (`1k → 2k → 4k → 8k`) | Tỉ lệ số bước | Thời gian (ms) | Tỉ lệ thời gian | Khớp? |
|---|---|---|---|---|---|
| `dup_pairs` | `499500 → 1999000 → 7998000 → 31996000` | `4.00, 4.00, 4.00` | `40.81 → 148.76 → 645.29 → 3059.51` | `3.65, 4.34, 4.74` | **Khớp** (đều quanh `4`, tức $O(n^2)$) |
| `dup_sorted` | `999 → 1999 → 3999 → 7999` | `2.00, 2.00, 2.00` | `0.1295 → 0.2343 → 0.4435 → 1.1868` | `1.81, 1.89, 2.68` | **Lệch** ở `8k` (bộ đếm bỏ qua `sorted`) |
| `dup_set` | `1000 → 2000 → 4000 → 8000` | `2.00, 2.00, 2.00` | `0.1091 → 0.2098 → 0.4160 → 0.8486` | `1.92, 1.98, 2.04` | **Khớp sát** (đều quanh `2`, tức $O(n)$) |

### Phần việc bộ đếm bỏ qua
- Dù `dup_sorted` và `dup_set` có số bước gần như bằng nhau (`7999` và `8000`), thời gian thật **không bằng nhau**: ở `n = 8000`, `dup_sorted` (`1.1868 ms`) chậm hơn `dup_set` (`0.8486 ms`) vì bộ đếm của `dup_sorted` chỉ đếm vòng lặp so kề mà **bỏ qua toàn bộ chi phí của `sorted(codes)`** (sao chép mảng và sắp xếp).
- Đo riêng `sorted` ở `n = 8.000`:
  - Danh mục đã xếp sẵn (`list(range(8000))`): **`0.0628 ms`**
  - Danh mục bị xáo trộn (`random.Random(1).shuffle`): **`1.1934 ms`** (chậm hơn **18.99 lần**)
- **Vì sao:** Python dùng thuật toán **Timsort**. Trên dữ liệu đã xếp sẵn, Timsort chỉ quét một lượt và nhận ra toàn bộ mảng là một dãy tăng sẵn (1 *run*) nên tốn $O(n)$ phép so sánh; khi xáo trộn, không có *run* dài sẵn có nên phải chia nhỏ và trộn nhiều tầng, tốn $O(n \log n)$ phép so sánh và thao tác bộ nhớ.

### Kết luận và đề xuất
- **Khi nào đếm bước đủ:** khi bộ đếm bao phủ mọi thao tác lặp/tính toán chính tỉ lệ với đầu vào (như `dup_pairs`, `dup_set`), giúp đọc nhanh bậc tăng trưởng không phụ thuộc tải máy.
- **Khi nào phải đo thời gian:** khi hàm gọi thư viện/tiền xử lý ẩn (như `sorted`), khi so sánh hai thuật toán cùng nhóm tỉ lệ ($O(n)$ vs $O(n \log n)$ cùng cho tỉ lệ quanh `2`), hoặc khi cần kiểm tra hằng số thực thi, bộ nhớ đệm và ngưỡng thời gian thật.
- **Đề xuất đếm công bằng hơn cho `dup_sorted`:** bọc mỗi phần tử trong một lớp đếm phép so sánh (tăng biến đếm trong `__lt__` / `__eq__`) hoặc tự cài hàm *merge sort* có tăng biến đếm để cộng cả số phép so sánh khi sắp xếp vào tổng số bước.

### Nguồn đã đọc
- Python Software Foundation — `timeit`: https://docs.python.org/3/library/timeit.html
- Python Software Foundation — *Sorting Techniques* (Timsort & tính ổn định/thích nghi trên dữ liệu đã xếp): https://docs.python.org/3/howto/sorting.html

# Phân tích và thiết kế: lịch hẹn Vinmec

## 1. Input / Output

| Chức năng / phương thức            | Dữ liệu nhập (kiểu)                                                                   | Kết quả khi hợp lệ                                                                     | Thông báo trong các bẫy                                                                                                                             |
| ---------------------------------- | ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ScheduleV1(items=())`             | `items`: iterable các cặp `(giờ, mã)`; mặc định là tuple rỗng                         | Khởi tạo lịch `_items` và tập `_used_codes`; không có giá trị trả về riêng (`None`)    | Khi khởi tạo từ lịch có sẵn, các mã trong lịch phải được ghi nhận để tránh trùng. Khi chuyển giải pháp, còn phải giữ cả mã đã được gọi ra trước đó. |
| `ScheduleV1.add(code, time_text)`  | `code`: chuỗi mã hẹn; `time_text`: chuỗi giờ `HH:MM`                                  | Thêm lịch, xếp lại toàn bộ lịch, trả về thứ hạng kiểu `int` (đếm từ 1)                 | `Mã hẹn phải có dạng VM và 4 chữ số`; `Mã hẹn đã có: <mã>`; `Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00`.                                       |
| `ScheduleV2.add(code, time_text)`  | Giống `ScheduleV1.add`                                                                | Chèn lịch vào đúng vị trí trong lịch đã có thứ tự, trả về thứ hạng kiểu `int`          | Phải phát sinh đúng các lỗi và theo cùng thứ tự kiểm tra như V1 để hai giải pháp có cùng kết quả.                                                   |
| `pop_next()`                       | Không có tham số ngoài `self`                                                         | Xóa và trả về lịch sớm nhất dạng tuple `(giờ, mã)`                                     | Nếu lịch rỗng: `Không còn lịch hẹn`. Mã đã gọi vẫn nằm trong `_used_codes`, không được dùng lại.                                                    |
| `snapshot()`                       | Không có tham số ngoài `self`                                                         | Trả về bản sao kiểu `list` gồm các cặp `(giờ, mã)` theo thứ tự khám                    | Không trả trực tiếp `_items`, tránh để bên ngoài sửa dữ liệu bên trong đối tượng.                                                                   |
| `switch(schedule, which)`          | `schedule`: đối tượng `ScheduleV1` hoặc `ScheduleV2`; `which`: chuỗi `"1"` hoặc `"2"` | Trả về đối tượng mới của giải pháp được chọn, giữ nguyên lịch và toàn bộ mã đã sử dụng | Lựa chọn khác `"1"`, `"2"`: `Giải pháp phải là 1 hoặc 2`.                                                                                           |
| `benchmark(sizes=(100, 200, 400))` | `sizes`: tuple/list các số nguyên là số lịch cần đo                                   | Trả về list các tuple `(n, ms_v1, ms_v2)`                                              | Dùng cùng dữ liệu cho hai giải pháp; dữ liệu ngẫu nhiên phải có hạt giống cố định để kết quả có thể tái lập.                                        |
| Menu chức năng 1                   | Không có dữ liệu bổ sung                                                              | In lịch theo thứ tự giờ tăng dần, cùng giờ theo mã tăng dần                            | Nếu lịch rỗng, hiển thị trạng thái lịch trống theo quy ước của chương trình.                                                                        |
| Menu chức năng 2                   | Mã hẹn và giờ khám nhập từ bàn phím                                                   | In `Đã thêm, đứng thứ <k> trong lịch`                                                  | Bắt lỗi và in `Lỗi: <thông báo>`; chương trình tiếp tục chạy.                                                                                       |
| Menu chức năng 3                   | Không có dữ liệu bổ sung                                                              | In `Mời bệnh nhân <mã> (hẹn <giờ>)`                                                    | Lịch rỗng: in `Lỗi: Không còn lịch hẹn`.                                                                                                            |
| Menu chức năng 4                   | Lựa chọn giải pháp `1` hoặc `2`                                                       | Chuyển đối tượng lịch và in `Đang dùng giải pháp <số>`                                 | Lựa chọn sai: in `Lỗi: Giải pháp phải là 1 hoặc 2`; lịch và mã đã dùng không mất.                                                                   |
| Menu chức năng 5                   | Không có dữ liệu bổ sung                                                              | In bảng thời gian của hai giải pháp                                                    | Dùng kết quả đo trên cùng các cỡ dữ liệu.                                                                                                           |
| Menu chức năng 6                   | Không có dữ liệu bổ sung                                                              | In `Tạm biệt!` và kết thúc chương trình                                                | Không được lặp menu sau khi chọn thoát.                                                                                                             |

**Quy tắc dữ liệu:** Mã hẹn có dạng `VM` theo sau đúng 4 chữ số, không phân biệt chữ hoa/thường. Giờ khám có dạng `HH:MM`, nằm trong khoảng từ `07:00` đến `17:00`. Lịch được lưu theo cặp `(giờ, mã)` để so sánh theo giờ trước, sau đó theo mã.

## 2. Luồng chương trình

### Luồng xử lý của hai giải pháp

- Khi tạo đối tượng, sao chép dữ liệu đầu vào thành danh sách lịch `_items` và ghi nhận các mã đã sử dụng trong `_used_codes`.
- Khi gọi `add(code, time_text)`, chuẩn hóa/kiểm tra mã trước, kiểm tra mã trùng tiếp theo, rồi kiểm tra giờ. Nếu hợp lệ, V1 thêm vào cuối và xếp lại toàn bộ; V2 tìm vị trí và chèn trực tiếp.
- Khi gọi `pop_next()`, nếu lịch rỗng thì phát sinh `ValueError("Không còn lịch hẹn")`. Nếu không rỗng, lấy phần tử đầu danh sách, xóa khỏi `_items` và trả về cặp `(giờ, mã)`. Không xóa mã khỏi `_used_codes`.
- `snapshot()` trả về bản sao `_items`.
- `switch()` tạo đối tượng của giải pháp mới từ snapshot, sau đó sao chép toàn bộ `_used_codes`, kể cả các mã đã được gọi ra.

### Mã giả cho `add()`

```text
NHẬN code, time_text
Chuẩn hóa và kiểm tra code
NẾU code đã có trong used_codes: báo lỗi mã trùng
Kiểm tra time_text

NẾU là ScheduleV1:
    Thêm (time_text, code) vào cuối items
    Dùng Selection Sort xếp lại toàn bộ items
    Tìm vị trí của code và trả về vị trí + 1

NẾU là ScheduleV2:
    Tìm vị trí đầu tiên mà lịch mới đứng trước lịch đang xét
    Tạo một ô trống ở cuối danh sách
    Dịch các lịch từ cuối về vị trí cần chèn sang phải một ô
    Gán (time_text, code) vào vị trí tìm được
    Trả về vị trí + 1

Thêm code vào used_codes
```

### Luồng menu `main.py`

1. Tạo lịch ban đầu bằng `make_schedule()`; mặc định sử dụng `ScheduleV2`.
2. Hiển thị menu và nhận lựa chọn trong vòng lặp.
3. Chọn 1: lấy `snapshot()` và in từng lịch.
4. Chọn 2: nhập mã, giờ; gọi `schedule.add()`; bắt `ValueError` và in lỗi.
5. Chọn 3: gọi `schedule.pop_next()`; bắt lỗi nếu lịch rỗng.
6. Chọn 4: nhập `1` hoặc `2`, gọi `switch()` và **gán lại** `schedule` bằng đối tượng mới.
7. Chọn 5: gọi `benchmark()` và in bảng đo.
8. Chọn 6: in `Tạm biệt!` và thoát vòng lặp. Lựa chọn khác thì in thông báo không hợp lệ và quay lại menu.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

### Giải pháp 1 – ScheduleV1: thêm cuối rồi xếp lại toàn bộ lịch

**Ý tưởng:** Lịch hiện tại luôn có thứ tự khám. Khi thêm lịch mới, V1 đưa lịch vào cuối danh sách rồi sử dụng Selection Sort để xếp lại toàn bộ danh sách theo khóa `(giờ, mã)`. Sau đó duyệt danh sách để tìm mã vừa thêm và trả về thứ hạng (vị trí cộng 1). Cách này dễ hình dung nhưng lặp lại nhiều phép so sánh, kể cả các lịch vốn đã đúng thứ tự.

**Quy tắc so sánh:** Lịch A đứng trước lịch B nếu giờ của A sớm hơn giờ của B; nếu giờ bằng nhau thì mã của A nhỏ hơn mã của B.

**Ví dụ:** Lịch mẫu trước khi thêm:

```text
07:45 | VM1002
08:30 | VM1001
08:30 | VM1004
10:15 | VM1003
```

Thêm `VM1005` lúc `07:00`. V1 thêm lịch vào cuối, sau đó Selection Sort lại cả 5 lịch. Kết quả:

```text
07:00 | VM1005   <- đứng thứ 1
07:45 | VM1002
08:30 | VM1001
08:30 | VM1004
10:15 | VM1003
```

**Mã giả:**

```text
KIỂM TRA mã và giờ
NẾU mã đã sử dụng: báo lỗi
THÊM (giờ, mã) vào cuối items
THÊM mã vào used_codes

VỚI i từ 0 đến n - 2:
    min_index = i
    VỚI j từ i + 1 đến n - 1:
        NẾU items[j] đứng trước items[min_index] theo (giờ, mã):
            min_index = j
    NẾU min_index khác i:
        ĐỔI CHỖ items[i] và items[min_index]

DUYỆT items để tìm mã vừa thêm
TRẢ VỀ vị trí + 1
```

### Giải pháp 2 – ScheduleV2: chèn trực tiếp vào vị trí phù hợp

**Ý tưởng:** Vì lịch đã được giữ đúng thứ tự sau mỗi thao tác, không cần xếp lại toàn bộ. V2 duyệt từ đầu để tìm vị trí đầu tiên mà lịch mới phải đứng trước, tạo chỗ trống ở cuối, dịch các lịch phía sau sang phải và đặt lịch mới vào chỗ trống. Mỗi lịch cũ chỉ cần được xét để tìm vị trí và có thể dịch tối đa một lần.

**Ví dụ:** Với lịch mẫu trên, thêm `VM1005` lúc `07:00`. Khi so sánh với lịch đầu tiên `07:45 | VM1002`, thấy `07:00` sớm hơn nên vị trí chèn là đầu danh sách. Dịch bốn lịch hiện có sang phải một vị trí rồi đặt lịch mới vào đầu:

```text
07:00 | VM1005   <- chèn vào vị trí 1
07:45 | VM1002
08:30 | VM1001
08:30 | VM1004
10:15 | VM1003
```

**Mã giả:**

```text
KIỂM TRA mã và giờ
NẾU mã đã sử dụng: báo lỗi

position = 0
TRONG KHI position < số lịch:
    current = items[position]
    NẾU giờ mới < giờ current:
        DỪNG
    NẾU giờ mới = giờ current VÀ mã mới < mã current:
        DỪNG
    position = position + 1

THÊM một ô trống ở cuối items
i = vị trí cuối
TRONG KHI i > position:
    items[i] = items[i - 1]
    i = i - 1

items[position] = (giờ mới, mã mới)
THÊM mã mới vào used_codes
TRẢ VỀ position + 1
```

**Khác biệt chính:** V1 sắp xếp lại tất cả lịch sau mỗi lần thêm; V2 chỉ tìm vị trí và dịch phần tử cần thiết. Cả hai phải trả cùng thứ hạng, cùng thông báo lỗi và cùng snapshot sau cùng một chuỗi thao tác.

## 4. Số phép so sánh mỗi lần thêm

Gọi `n` là số lịch đang có trước khi thêm; sau khi thêm sẽ có `m = n + 1` lịch.

| Nội dung                                   |                         ScheduleV1 (Selection Sort) |                                                               ScheduleV2 (chèn trực tiếp) |
| ------------------------------------------ | --------------------------------------------------: | ----------------------------------------------------------------------------------------: |
| Số lần so sánh hai lịch để xác định thứ tự |                         Chính xác `m × (m - 1) / 2` | Tối đa `n` lịch được kiểm tra để tìm vị trí; mỗi lịch so giờ, nếu cùng giờ thì so thêm mã |
| Số lần dịch/đổi chỗ                        | Selection Sort thực hiện tối đa `m - 1` lần đổi chỗ |                                                             Tối đa `n` lần dịch sang phải |
| Công việc tìm thứ hạng                     |              Duyệt tối đa `m` phần tử để tìm mã mới |                                                    Có sẵn `position`, không cần duyệt lại |
| Độ phức tạp cho một lần thêm               |                                             `O(n²)` |                                                                                    `O(n)` |

Số phép so sánh khóa của V1 theo một số kích thước:

| Số lịch trước khi thêm (`n`) | Số lịch sau khi thêm (`m`) | So sánh Selection Sort `m × (m - 1) / 2` |
| ---------------------------: | -------------------------: | ---------------------------------------: |
|                          100 |                        101 |                                    5.050 |
|                          200 |                        201 |                                   20.100 |
|                          400 |                        401 |                                   80.200 |
|                        5.000 |                      5.001 |                               12.502.500 |

Với V2, số lịch phải kiểm tra để tìm vị trí không vượt quá `n`; nếu lịch mới đứng đầu thì chỉ cần xét lịch đầu tiên, còn nếu lịch mới muộn nhất thì phải xét hết `n` lịch. Số phần tử phải dịch cũng không vượt quá `n`.

Nếu thêm lần lượt `N` lịch từ một lịch rỗng, V1 phải Selection Sort sau mỗi lần thêm, nên tổng số so sánh sắp xếp là:

`0 + 1 + 3 + ... + N(N - 1)/2 = N(N - 1)(N + 1)/6 = O(N³)`.

V2 tìm vị trí và dịch tối đa số phần tử hiện có ở mỗi lần thêm; tổng số thao tác trong trường hợp xấu nhất là `O(N²)`. Đây là lý do V2 phù hợp hơn với yêu cầu thêm 5.000 lịch trong 2 giây.

## 5. So sánh 5 tiêu chí và số đo

| Tiêu chí           | Giải pháp 1 – ScheduleV1                                                                                                   | Giải pháp 2 – ScheduleV2                                                                                         |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Tốc độ             | Mỗi lần thêm phải Selection Sort cả lịch, `O(n²)`; thêm lần lượt N lịch có tổng chi phí `O(N³)`.                           | Mỗi lần thêm tìm vị trí và dịch phần tử, `O(n)`; thêm lần lượt N lịch có tổng chi phí `O(N²)`.                   |
| Bộ nhớ             | Lưu danh sách lịch `O(n)` và tập mã đã sử dụng `O(u)`; không cần tạo thêm một danh sách sắp xếp riêng nếu sắp xếp tại chỗ. | Cũng lưu danh sách lịch `O(n)` và tập mã đã sử dụng `O(u)`; chèn trực tiếp nên không cần tạo danh sách lịch mới. |
| Kết quả đo         | Thời gian tham khảo trong README: 100 lịch `8.7 ms`, 200 lịch `51.3 ms`, 400 lịch `456.5 ms`.                              | Thời gian tham khảo trong README: 100 lịch `0.3 ms`, 200 lịch `0.9 ms`, 400 lịch `3.4 ms`.                       |
| Dễ đọc, dễ bảo trì | Ý tưởng đơn giản: thêm rồi sắp xếp. Tuy nhiên phải viết thuật toán sắp xếp và tìm lại vị trí.                              | Cần hiểu cách tìm vị trí và dịch phần tử, code dài hơn một chút; không phải sắp xếp lại toàn bộ.                 |
| Phù hợp bối cảnh   | Phù hợp làm giải pháp ban đầu để đối chiếu; không phù hợp khi số lịch tăng lớn và thêm liên tục.                           | Phù hợp hơn với lịch luôn được duy trì có thứ tự và yêu cầu thêm 5.000 lịch trong 2 giây.                        |

### Bảng ghi số đo trên máy thực hiện bài

Các số trong README là số tham khảo của máy soạn đề (Python 3.13.18), không phải số đo trên máy cá nhân. Chạy `benchmark()` trên máy đang làm bài rồi điền kết quả thực tế vào bảng sau.

|   n | Giải pháp 1 (ms) – máy thực hiện | Giải pháp 2 (ms) – máy thực hiện |
| --: | -------------------------------: | -------------------------------: |
| 100 |                         **\_\_** |                         **\_\_** |
| 200 |                         **\_\_** |                         **\_\_** |
| 400 |                         **\_\_** |                         **\_\_** |

Phiên bản Python: ********\_\_\_\_********

Máy đo / hệ điều hành: ********\_\_\_\_********

Lệnh lấy số đo:

```powershell
python -c "from lich_hen import benchmark; print(benchmark())"
```

**Nhận xét số đo:** Khi `n` tăng, thời gian V1 tăng nhanh do mỗi lần thêm đều xếp lại toàn bộ lịch. V2 chỉ tìm vị trí và dịch phần tử nên thời gian tăng chậm hơn. Số đo cụ thể có thể khác nhau tùy CPU, hệ điều hành và phiên bản Python; cần dùng kết quả chạy thật trên máy thực hiện bài để hoàn thiện báo cáo.

## 6. Lựa chọn

Chọn **ScheduleV2** làm giải pháp mặc định vì lịch hẹn được giữ theo thứ tự khám sau mỗi lần thêm. Khi nhận lịch mới, V2 chỉ cần tìm vị trí phù hợp và dịch các lịch đứng sau sang phải, không phải Selection Sort lại toàn bộ danh sách. Do đó, một lần thêm có độ phức tạp `O(n)` thay vì `O(n²)` của V1; tổng chi phí thêm nhiều lịch cũng giảm từ `O(N³)` xuống `O(N²)` trong trường hợp xấu nhất.

ScheduleV1 vẫn được giữ lại làm giải pháp đối chiếu hiệu năng. Hai class có cùng giao diện `add()`, `pop_next()` và `snapshot()`, nên menu có thể chuyển đổi giữa hai giải pháp. Khi chuyển, cần sao chép cả lịch hiện có và `_used_codes`; nếu chỉ sao chép lịch đang chờ thì mã của bệnh nhân đã được gọi có thể bị thêm lại, vi phạm quy tắc mã hẹn không trùng.

Vì vậy, chương trình khởi động bằng ScheduleV2, cho phép chọn ScheduleV1 để so sánh, và tiếp tục dùng ScheduleV2 cho thao tác thêm lịch trong tình huống có nhiều lịch hẹn.

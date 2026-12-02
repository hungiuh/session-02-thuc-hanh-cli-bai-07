# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 Xem tóm tắt | Hai sổ (list) | Số giao dịch và tổng tiền của từng sổ | Sổ rỗng: 0 giao dịch, tổng 0 |
| 2 Thêm giao dịch | Chọn sổ, mã, số tiền | In mã đã thêm, số tiền và tổng giao dịch | Mã sai, mã trùng hoặc tiền không dương: `Lỗi: <thông báo>` |
| 3 Đối soát | Chọn giải pháp 1/2 | Ba nhóm; mã tăng dần; nhóm rỗng `(không có)` | Phụ chọn sai: `Lựa chọn không hợp lệ.` |
| 4 Benchmark | sizes cố định | Bảng ms theo n | Không có |
| 5 Thoát | Không có | `Đã lưu biên bản đối soát. Tạm biệt!` | Menu chính sai: thông báo lỗi và hỏi lại |

## 2. Luồng chương trình

Tạo hai bản sao sổ mẫu. Lặp menu chính; chức năng 2 gọi `add_tx`, bắt `ValueError`, không đổi sổ khi dữ liệu sai. Chức năng 3 gọi một trong hai hàm đối soát rồi in ba nhóm. Chức năng 4 chạy benchmark. Chọn 5 thì thoát.

## 3. Hai giải pháp đối soát

### Giải pháp 1

Duyệt từng giao dịch ở sổ hệ thống và tìm mã tương ứng trong sổ ngân hàng bằng vòng lặp tuyến tính; duyệt tiếp giao dịch ngân hàng để tìm mã chỉ có ở ngân hàng. Dữ liệu mẫu: VP1005 chỉ ở hệ thống, VP1004 chỉ ở ngân hàng, VP1003 lệch 89.000/98.000.

Mã giả: với mỗi tx trong system tìm tx có cùng mã trong bank; đối sánh tiền; sau đó duyệt ngược bank để tìm mã không có trong system.

### Giải pháp 2

Dựng ánh xạ mã→tiền cho mỗi sổ bằng dictionary, rồi lấy hiệu tập mã và tìm mã có tiền khác. Dữ liệu mẫu cho cùng kết quả ba nhóm.

Mã giả: map1[code]=amount, map2[code]=amount; chỉ hệ thống = key thuộc map1 nhưng không thuộc map2; chỉ ngân hàng = ngược lại; lệch = key thuộc cả hai và amount khác.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n*m) trường hợp hai sổ n,m phần tử; 24.3/91.0/339.9 ms | O(n+m) trung bình; 0.37/0.50/1.05 ms |
| Bộ nhớ phụ | O(n+m) cho ba kết quả | O(n+m) cho hai map và ba kết quả |
| Độ dễ đọc | Dễ hiểu, so sánh trực tiếp | Rõ nhưng cần hiểu map |
| Dễ bảo trì | Thao tác lồng nhiều vòng lặp | Tách phép tìm kiếm bằng key |
| Phù hợp ngày sale | Không, 100.000 giao dịch chậm | Có, xử lý dưới ngưỡng |

Phiên bản Python, máy đo:

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 24.346 | 0.374 |
| 2.000 | 91.041 | 0.496 |
| 4.000 | 339.937 | 1.052 |

Lựa chọn giải pháp 2 vì tìm kiếm bằng map trung bình O(1), thời gian tăng gần tuyến tính khi n tăng, thay vì tích hai sổ.

# Google AI Pro Trial Launcher

Công cụ quét và mở hộp thoại thanh toán dùng thử miễn phí (`$0.00` / `0đ` kỳ đầu) cho các gói **Google AI Pro** thông qua Google Play Billing trên giả lập Android (MuMu / LDPlayer), kèm giao diện terminal pixel-art tương tác để tự chọn từng gói từ cao xuống thấp hoặc gộp nhiều gói.

## Kết quả thực tế

<p align="center">
  <img src="assets/result-18m.jpg" width="320" alt="Google AI Pro (5 TB) - Dùng thử 18 tháng" />
</p>

## Tính năng chính

- **Giao diện Pixel Terminal tương tác (`ChonGoi_Pro_Trial.bat`)**:
  - Tự dò thiết bị ADB / MuMu đang chạy.
  - Quét các SKU dùng thử Google AI Pro miễn phí kỳ đầu và sắp xếp từ thời hạn cao đến thấp (18 tháng → 2 tháng), hiển thị đủ cả 9 gói cốt lõi (gồm cả gói hết suất / đã dùng để tiện theo dõi).
  - Cho phép mở từng gói (`1`, `2`, ...), gộp nhiều gói đã chọn (`1,2,3`), gộp tất cả (`A`), hoặc quét lại (`R`).
  - Giữ phiên Frida sống xuyên suốt để thử nhiều gói liên tiếp trên MuMu mà không bị tự đóng hộp thoại thanh toán.
- **Chế độ dòng lệnh / gộp nhanh (`pro_trials.py`)**: Hỗ trợ `--scan`, `--serial`, `--skus`, `--hold`, `--list-devices`, cùng hai file chạy nhanh `只扫描_不开单.bat` và `开通Pro试用叠加.bat`.

## Yêu cầu môi trường

- Windows + Python 3.9+ (đã cài gói `frida`: `pip install frida`)
- Giả lập Android (MuMu Player 12 / LDPlayer) đã bật **ROOT** và **ADB**
- Đã cài **Google One** và **Google Play Store**, đăng nhập tài khoản chưa có gói Google One đang hoạt động
- Kết nối mạng ổn định (đặc biệt ~15 giây lúc Play Store xử lý xác nhận đăng ký)

## Cách dùng nhanh

1. Mở giả lập MuMu (đã bật Root + ADB) và đăng nhập tài khoản Google cần kiểm tra.
2. Chạy file **`ChonGoi_Pro_Trial.bat`**.
3. Chọn số thứ tự thiết bị (nhấn `Enter` để chọn mặc định thiết bị `[1]`).
4. Chọn số gói muốn test (nên thử từ `[1]` cao nhất trở xuống), xác nhận trên màn hình MuMu và kiểm tra giá hôm nay là `US$0.00` / `0 đ`.

Xem thêm tài liệu kỹ thuật gốc và bảng xử lý lỗi chi tiết tại [`使用说明.md`](使用说明.md).

# Đồ án: Phát hiện lỗi Spaghetti khi in 3D bằng Camera + YOLOv8

Dự án này giúp bạn xây dựng một hệ thống hoàn chỉnh: dùng camera theo dõi máy in 3D,
tự động phát hiện lỗi "spaghetti" (nhựa bị rối), và gửi cảnh báo qua Telegram.

## Cấu trúc thư mục

```
spaghetti_detector/
├── README.md                  ← file bạn đang đọc
├── requirements.txt            ← danh sách thư viện cần cài
├── config.yaml                 ← cấu hình chung (sửa ở đây, không cần sửa code)
├── models/                     ← nơi lưu model sau khi train xong
└── src/
    ├── 1_test_camera.py        ← Bước 1: kiểm tra camera hoạt động
    ├── 2_detect_realtime.py    ← Bước 5: chạy phát hiện lỗi real-time
```

## Thứ tự thực hiện (làm lần lượt, đừng nhảy cóc)

### Bước 1 — Cài đặt môi trường

```bash
# Tạo môi trường ảo (khuyến nghị, giúp không xung đột thư viện)
python -m venv venv

# Kích hoạt môi trường ảo
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Cài các thư viện cần thiết
pip install -r requirements.txt
```

### Bước 1 — Kiểm tra camera

```bash
python src/1_test_camera.py
```
Nếu thấy cửa sổ hiện hình ảnh từ webcam → camera hoạt động tốt, nhấn `q` để thoát.
Nếu báo lỗi không mở được camera → thử đổi số trong `CAMERA_INDEX` ở file `config.yaml` (thử 0, 1, 2...).

### Bước 3 - Khởi chạy camera

Camera sẽ khởi chạy vào chụp hình với tần số 5s 1 bức để thu thập dữ liệu của sản phầm đag khởi chạy
Camera sẽ phát hiện được các lối :
spagetty
stringing
overextrution
underextrution
sau khi phát lỗi sẽ phát lệnh cancel print của klipper/ marlin.
models của tôi là train với mô hình học máy yolov8 và lấy dataset của robotflow ( khỏng 30000 ảnh)

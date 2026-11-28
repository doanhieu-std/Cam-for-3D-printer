# Đồ án: Phát hiện lỗi Spaghetti khi in 3D bằng Camera + YOLOv8

Dự án này giúp bạn xây dựng một hệ thống hoàn chỉnh: dùng camera theo dõi máy in 3D,
tự động phát hiện lỗi "spaghetti" (nhựa bị rối), và gửi cảnh báo qua Telegram.

## Cấu trúc thư mục

```
spaghetti_detector/
├── README.md                  ← file bạn đang đọc
├── requirements.txt            ← danh sách thư viện cần cài
├── config.yaml                 ← cấu hình chung (sửa ở đây, không cần sửa code)
├── dataset/                    ← nơi chứa dữ liệu ảnh (sẽ được tải về ở Bước 2)
├── models/                     ← nơi lưu model sau khi train xong
└── src/
    ├── 1_test_camera.py        ← Bước 1: kiểm tra camera hoạt động
    ├── 2_download_dataset.py   ← Bước 2: tải dataset từ Roboflow
    ├── 3_capture_own_images.py ← Bước 3 (tuỳ chọn): tự chụp thêm ảnh máy in của bạn
    ├── 4_train_model.py        ← Bước 4: train model YOLOv8
    ├── 5_detect_realtime.py    ← Bước 5: chạy phát hiện lỗi real-time
    └── telegram_alert.py       ← module gửi cảnh báo Telegram (được gọi từ bước 5)
```

## Thứ tự thực hiện (làm lần lượt, đừng nhảy cóc)

### Bước 0 — Cài đặt môi trường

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

### Bước 2 — Tải dataset từ Roboflow

1. Vào https://roboflow.com , tạo tài khoản miễn phí.
2. Vào phần Settings → lấy **API Key** của bạn (dạng chuỗi ký tự dài).
3. Vào Roboflow Universe, tìm 1 trong các dataset gợi ý:
   - `sylucauc/3d-printing-failure-detection`
   - `spaghettidetect/3d-printing-flaws`
4. Mở dataset đó, bấm nút "Download Dataset" → chọn format **YOLOv8** → sẽ hiện đoạn code mẫu có sẵn `workspace`, `project`, `version` — copy các giá trị này vào file `config.yaml`.
5. Mở file `config.yaml`, điền `roboflow_api_key`, `roboflow_workspace`, `roboflow_project`, `roboflow_version`.
6. Chạy:
```bash
python src/2_download_dataset.py
```
Dataset sẽ được tải về thư mục `dataset/`.

### Bước 3 (tuỳ chọn nhưng nên làm) — Tự chụp thêm ảnh từ máy in của bạn

```bash
python src/3_capture_own_images.py
```
- Đặt camera hướng vào bàn in.
- In một mẫu vật bình thường, thỉnh thoảng nhấn phím `n` để lưu ảnh vào thư mục `normal`.
- Cố ý tạo lỗi spaghetti (ví dụ rút filament ra giữa chừng, tắt quạt làm mát), nhấn phím `s` để lưu ảnh vào thư mục `spaghetti`.
- Mục tiêu: chụp ít nhất 100-200 ảnh mỗi loại.
- Sau đó bạn cần lên Roboflow, tạo project riêng, upload các ảnh này lên và tự gán nhãn (vẽ khung bao quanh vùng spaghetti), rồi merge vào dataset chính ở Bước 2 (Roboflow có tính năng gộp dataset).

### Bước 4 — Train model

```bash
python src/4_train_model.py
```
- Quá trình train sẽ mất từ vài chục phút đến vài giờ tuỳ vào máy tính (nếu có GPU sẽ nhanh hơn nhiều).
- Nếu máy bạn không có GPU, khuyến nghị chạy trên Google Colab (miễn phí GPU) — xem hướng dẫn trong file `4_train_model.py`.
- Sau khi train xong, model tốt nhất sẽ được lưu tại `models/best.pt`.

### Bước 5 — Chạy phát hiện lỗi real-time

1. Đăng ký Telegram Bot (xem hướng dẫn trong `telegram_alert.py`).
2. Điền `telegram_bot_token` và `telegram_chat_id` vào `config.yaml`.
3. Chạy:
```bash
python src/5_detect_realtime.py
```
Hệ thống sẽ mở camera, liên tục kiểm tra, và gửi cảnh báo Telegram khi phát hiện spaghetti.

## Ghi chú quan trọng cho báo cáo đồ án

- Toàn bộ code trong dự án này là điểm khởi đầu — bạn nên đọc hiểu, tuỳ chỉnh, và ghi chú lại
  trong báo cáo phần nào bạn tự viết/tự điều chỉnh (ví dụ: logic voting chống báo nhầm,
  cách bạn thu thập và gán nhãn dataset riêng, các thông số bạn tự điều chỉnh khi train).
- Nên lưu lại số liệu quá trình train (precision, recall, mAP) — YOLOv8 tự động lưu các biểu đồ
  này vào thư mục `runs/detect/train/` sau khi train xong, rất hữu ích để đưa vào báo cáo.

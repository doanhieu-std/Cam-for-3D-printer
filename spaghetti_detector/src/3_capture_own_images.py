"""
BƯỚC 3 (tuỳ chọn nhưng nên làm): Tự chụp ảnh từ máy in của bạn
-----------------------------------------------------------------
Dataset tải từ Roboflow ở Bước 2 giúp model học được đặc điểm chung của lỗi
spaghetti. Nhưng để model hoạt động tốt NHẤT với chính máy in, camera, ánh
sáng phòng của bạn, nên tự chụp thêm một số ảnh thực tế để sau này gộp vào
dataset và train lại (gọi là "fine-tune").

Cách dùng:
1. Đặt camera cố định, hướng vào bàn in.
2. Chạy file này:
       python src/3_capture_own_images.py
3. Trong lúc in bình thường -> nhấn phím 'n' để lưu ảnh vào thư mục normal/
4. Khi cố ý tạo lỗi spaghetti (rút filament, tắt quạt làm mát...) -> nhấn
   phím 's' để lưu ảnh vào thư mục spaghetti/
5. Nhấn phím 'q' để thoát.
6. Mục tiêu: chụp tối thiểu 100-200 ảnh mỗi loại, ở nhiều góc độ/thời điểm
   khác nhau trong quá trình in để tăng đa dạng dữ liệu.

LƯU Ý: các ảnh trong thư mục spaghetti/ này CHƯA có nhãn (chưa có bounding
box đánh dấu vùng lỗi). Bạn cần tự upload lên Roboflow và vẽ khung nhãn thủ
công (Roboflow có công cụ gán nhãn trực quan, dễ dùng), rồi mới gộp vào
dataset chính để train.
"""

import cv2
import yaml
import os
from datetime import datetime


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    config = load_config()
    camera_index = config["camera_index"]

    # Tạo các thư mục lưu ảnh nếu chưa có
    base_dir = os.path.join(os.path.dirname(__file__), "..", "dataset", "own_captures")
    normal_dir = os.path.join(base_dir, "normal")
    spaghetti_dir = os.path.join(base_dir, "spaghetti")
    os.makedirs(normal_dir, exist_ok=True)
    os.makedirs(spaghetti_dir, exist_ok=True)

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        print("LỖI: Không mở được camera. Kiểm tra lại camera_index trong config.yaml")
        return

    print("Camera đã sẵn sàng.")
    print(" - Nhấn 'n' để lưu ảnh BÌNH THƯỜNG (normal)")
    print(" - Nhấn 's' để lưu ảnh LỖI SPAGHETTI (spaghetti)")
    print(" - Nhấn 'q' để thoát")

    normal_count = 0
    spaghetti_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Hiện số lượng ảnh đã chụp lên màn hình để dễ theo dõi
        display = frame.copy()
        text = f"Normal: {normal_count}  |  Spaghetti: {spaghetti_count}"
        cv2.putText(display, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.imshow("Chup anh - n=normal, s=spaghetti, q=thoat", display)

        key = cv2.waitKey(1) & 0xFF
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

        if key == ord("n"):
            filepath = os.path.join(normal_dir, f"normal_{timestamp}.jpg")
            cv2.imwrite(filepath, frame)
            normal_count += 1
            print(f"Đã lưu: {filepath}")

        elif key == ord("s"):
            filepath = os.path.join(spaghetti_dir, f"spaghetti_{timestamp}.jpg")
            cv2.imwrite(filepath, frame)
            spaghetti_count += 1
            print(f"Đã lưu: {filepath}")

        elif key == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"\nHoàn tất. Tổng cộng: {normal_count} ảnh normal, {spaghetti_count} ảnh spaghetti.")
    print(f"Ảnh được lưu tại: {base_dir}")
    print("Bước tiếp theo: upload các ảnh này lên Roboflow để gán nhãn, rồi gộp vào dataset chính.")


if __name__ == "__main__":
    main()

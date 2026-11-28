"""
BƯỚC 1: Kiểm tra camera hoạt động
----------------------------------
Đây là bước đầu tiên và đơn giản nhất - đây chính là "MẮT" của hệ thống.
Chạy file này để chắc chắn webcam của bạn hoạt động được với code trước khi
đi sang các bước phức tạp hơn.

Cách chạy:
    python src/1_test_camera.py

Nhấn phím 'q' trong cửa sổ hiển thị để thoát.
"""

import cv2
import yaml
import os

def load_config():
    """Đọc file config.yaml để lấy các cấu hình chung."""
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    config = load_config()
    camera_index = config["camera_index"]

    print(f"Đang thử mở camera với index = {camera_index} ...")
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print("LỖI: Không mở được camera.")
        print("Hãy thử đổi giá trị 'camera_index' trong config.yaml (thử 0, 1, 2...)")
        return

    print("Camera đã mở thành công! Nhấn phím 'q' để thoát cửa sổ.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("LỖI: Không đọc được frame từ camera.")
            break

        # Hiển thị frame lên màn hình
        cv2.imshow("Kiem tra Camera - Nhan 'q' de thoat", frame)

        # Thoát khi nhấn phím q
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Đã đóng camera. Hoàn tất kiểm tra.")


if __name__ == "__main__":
    main()

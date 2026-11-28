"""
BƯỚC 4: Train model YOLOv8 để nhận diện lỗi spaghetti
--------------------------------------------------------
File này dùng thư viện "ultralytics" (công cụ chính thức của YOLOv8) để
huấn luyện (train) model nhận diện lỗi spaghetti, dựa trên dataset đã tải
ở Bước 2 (và ảnh tự chụp ở Bước 3 nếu đã gộp vào).

LƯU Ý VỀ PHẦN CỨNG:
- Nếu máy bạn KHÔNG có GPU (card đồ hoạ rời NVIDIA), việc train vẫn chạy
  được nhưng sẽ RẤT CHẬM (có thể vài giờ thay vì vài chục phút).
- Khuyến nghị: train trên Google Colab (miễn phí, có GPU) thay vì máy cá
  nhân. Cách làm:
    1. Vào https://colab.research.google.com
    2. Tạo notebook mới, chọn Runtime -> Change runtime type -> GPU
    3. Upload thư mục "dataset/" của bạn lên Colab (hoặc upload lên Google
       Drive rồi mount vào Colab)
    4. Copy nội dung file này vào 1 cell của Colab và chạy
    5. Sau khi train xong, tải file "best.pt" về máy, đặt vào thư mục
       models/ của dự án này

Cách chạy (nếu chạy trên máy cá nhân):
    python src/4_train_model.py
"""

import yaml
import os
import glob
import shutil
from ultralytics import YOLO


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def find_data_yaml(dataset_dir):
    """
    Tự động tìm file data.yaml trong thư mục dataset (file này được Roboflow
    tự tạo sẵn ở Bước 2, mô tả đường dẫn train/valid/test và tên các lớp).
    """
    matches = glob.glob(os.path.join(dataset_dir, "**", "data.yaml"), recursive=True)
    if not matches:
        return None
    return matches[0]


def main():
    config = load_config()

    dataset_dir = os.path.join(os.path.dirname(__file__), "..", "dataset")
    data_yaml_path = find_data_yaml(dataset_dir)

    if data_yaml_path is None:
        print("LỖI: Không tìm thấy file data.yaml trong thư mục dataset/")
        print("Hãy chạy Bước 2 (2_download_dataset.py) trước để tải dataset về.")
        return

    print(f"Đã tìm thấy file cấu hình dataset: {data_yaml_path}")

    base_model = config["base_model"]
    epochs = config["train_epochs"]
    imgsz = config["train_imgsz"]

    print(f"Bắt đầu train model...")
    print(f"  - Model gốc: {base_model}")
    print(f"  - Số epochs: {epochs}")
    print(f"  - Kích thước ảnh: {imgsz}")
    print("Quá trình này có thể mất khá lâu, hãy kiên nhẫn chờ...")

    # Tải model gốc (chưa được train riêng cho spaghetti), model này đã
    # được train sẵn trên tập dữ liệu chung (COCO) nên đã biết nhận diện
    # hình khối cơ bản -- ta chỉ cần "dạy thêm" nó nhận diện spaghetti
    model = YOLO(base_model)

    # Bắt đầu train. Kết quả (model, biểu đồ, số liệu) sẽ tự động được lưu
    # vào thư mục runs/detect/train/
    results = model.train(
        data=data_yaml_path,
        epochs=epochs,
        imgsz=imgsz,
        patience=15,   
        device=0,    
        batch=16,
        workers=2,
        cache=False,
        project="runs/detect",
        name="train",
    )

    # Copy model tốt nhất sang thư mục models/ để dễ dùng ở Bước 5
    best_model_path = os.path.join("runs", "detect", "train", "weights", "best.pt")
    models_dir = os.path.join(os.path.dirname(__file__), "..", "models")
    os.makedirs(models_dir, exist_ok=True)
    destination = os.path.join(models_dir, "best.pt")

    if os.path.exists(best_model_path):
        shutil.copy(best_model_path, destination)
        print(f"\nĐã train xong! Model tốt nhất được lưu tại: {destination}")
    else:
        print(f"\nCẢNH BÁO: không tìm thấy file best.pt tại {best_model_path}")
        print("Kiểm tra lại thư mục runs/detect/train/weights/ để lấy model thủ công.")

    print("\nGợi ý: mở thư mục runs/detect/train/ để xem các biểu đồ đánh giá")
    print("(confusion matrix, precision-recall curve, mAP...) -- rất hữu ích")
    print("để đưa vào báo cáo đồ án của bạn.")


if __name__ == "__main__":
    main()

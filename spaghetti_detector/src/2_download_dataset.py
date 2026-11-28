"""
BƯỚC 2: Tải dataset từ Roboflow
--------------------------------
File này tự động tải bộ dữ liệu ảnh (đã có sẵn nhãn) từ Roboflow về máy bạn,
để chuẩn bị cho bước train model ở Bước 4.

TRƯỚC KHI CHẠY, bạn cần:
1. Tạo tài khoản tại https://roboflow.com (miễn phí)
2. Vào Settings -> lấy API Key của bạn
3. Tìm 1 dataset phù hợp trên Roboflow Universe, ví dụ:
   - https://universe.roboflow.com/sylucauc/3d-printing-failure-detection
   - https://universe.roboflow.com/spaghettidetect/3d-printing-flaws
4. Trên trang dataset đó, bấm "Download Dataset" -> chọn format "YOLOv8"
   -> Roboflow sẽ hiện đoạn code mẫu, trong đó có ghi rõ:
      - workspace  (tên workspace, ví dụ "sylucauc")
      - project    (tên project, ví dụ "3d-printing-failure-detection")
      - version    (số phiên bản, ví dụ 1)
5. Điền các giá trị trên vào file config.yaml (roboflow_api_key, roboflow_workspace,
   roboflow_project, roboflow_version)

Cách chạy:
    python src/2_download_dataset.py
"""

import yaml
import os
from roboflow import Roboflow


def load_config():
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    config = load_config()

    api_key = config["roboflow_api_key"]
    workspace = config["roboflow_workspace"]
    project_name = config["roboflow_project"]
    version_number = config["roboflow_version"]

    if "DIEN_" in api_key:
        print("LỖI: Bạn chưa điền roboflow_api_key trong config.yaml.")
        print("Xem hướng dẫn lấy API key trong phần docstring đầu file này.")
        return

    dataset_dir = os.path.join(os.path.dirname(__file__), "..", "dataset")
    os.makedirs(dataset_dir, exist_ok=True)
    os.chdir(dataset_dir)

    print(f"Đang kết nối tới Roboflow (workspace={workspace}, project={project_name})...")
    rf = Roboflow(api_key=api_key)
    project = rf.workspace(workspace).project(project_name)
    version = project.version(version_number)

    print("Đang tải dataset về (có thể mất vài phút tuỳ dung lượng)...")
    # format="yolov8" sẽ tạo sẵn cấu trúc thư mục train/valid/test + file data.yaml
    # đúng định dạng mà Bước 4 (train model) cần dùng
    dataset = version.download("yolov8")

    print("Tải xong!")
    print(f"Dataset đã được lưu tại: {dataset.location}")
    print("File cấu hình dataset (data.yaml) nằm trong thư mục đó -- Bước 4 sẽ tự tìm và dùng file này.")


if __name__ == "__main__":
    main()

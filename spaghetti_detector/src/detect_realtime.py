"""
BƯỚC 5: PHÁT HIỆN SPAGHETTI REAL-TIME
======================================

Camera
   ↓
YOLOv8
   ↓
Phát hiện spaghetti
   ↓
Voting
   ↓
NORMAL / SPAGHETTI DETECTED

Điều khiển:
    Q / ESC : thoát
"""

import cv2
import yaml
import os
import time
from collections import deque
from ultralytics import YOLO


# ============================================================
# 1. ĐỌC CONFIG
# ============================================================

def load_config():

    config_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "config.yaml"
    )

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ============================================================
# 2. KIỂM TRA 1 FRAME
# ============================================================

def check_frame_for_spaghetti(
    model,
    frame,
    class_name,
    confidence_threshold
):

    results = model.predict(
        source=frame,
        conf=confidence_threshold,
        verbose=False
    )

    result = results[0]

    detected = False
    best_confidence = 0.0

    # Kiểm tra các bounding box
    if result.boxes is not None:

        for box in result.boxes:

            cls_id = int(box.cls[0])

            detected_class_name = model.names[cls_id]

            confidence = float(box.conf[0])

            if detected_class_name == class_name:

                detected = True

                if confidence > best_confidence:
                    best_confidence = confidence

    # Vẽ bounding box lên ảnh
    annotated_frame = result.plot()

    return detected, best_confidence, annotated_frame


# ============================================================
# 3. MAIN
# ============================================================

def main():

    # --------------------------------------------------------
    # Đọc config
    # --------------------------------------------------------

    config = load_config()

    camera_index = config["camera_index"]

    capture_interval = config["capture_interval"]

    confidence_threshold = config["confidence_threshold"]

    class_name = config["detection_class_name"]

    voting_window = config["voting_window"]

    voting_required = config["voting_required"]


    # --------------------------------------------------------
    # Đường dẫn model
    # --------------------------------------------------------

    model_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "models",
        "best.pt"
    )


    if not os.path.exists(model_path):

        print()
        print("=" * 60)
        print("LỖI: KHÔNG TÌM THẤY MODEL")
        print("=" * 60)
        print(f"Đường dẫn: {model_path}")
        print()
        print("Hãy train model ở BƯỚC 4 trước.")
        print()

        return


    # --------------------------------------------------------
    # Load model
    # --------------------------------------------------------

    print()
    print("=" * 60)
    print("SPAGHETTI DETECTOR")
    print("=" * 60)

    print("Đang tải model...")
    print(model_path)

    model = YOLO(model_path)

    print("Đã tải model thành công.")

    print()
    print("Các class của model:")
    print(model.names)

    print()


    # --------------------------------------------------------
    # Mở camera
    # --------------------------------------------------------

    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():

        print("LỖI: Không thể mở camera.")

        return


    # --------------------------------------------------------
    # Voting
    # --------------------------------------------------------

    recent_detections = deque(
        maxlen=voting_window
    )


    # --------------------------------------------------------
    # FPS
    # --------------------------------------------------------

    fps_start_time = time.time()

    fps_counter = 0

    fps = 0


    print("=" * 60)
    print("HỆ THỐNG ĐANG GIÁM SÁT")
    print("=" * 60)
    print()
    print("Nhấn Q hoặc ESC để thoát.")
    print()


    # ========================================================
    # VÒNG LẶP
    # ========================================================

    try:

        while True:

            # ------------------------------------------------
            # Đọc camera
            # ------------------------------------------------

            ret, frame = cap.read()

            if not ret:

                print("Không đọc được frame.")

                time.sleep(1)

                continue


            # ------------------------------------------------
            # YOLO
            # ------------------------------------------------

            detected, confidence, annotated_frame = (
                check_frame_for_spaghetti(
                    model,
                    frame,
                    class_name,
                    confidence_threshold
                )
            )


            # ------------------------------------------------
            # Voting
            # ------------------------------------------------

            recent_detections.append(
                detected
            )

            positive_count = sum(
                recent_detections
            )


            # ------------------------------------------------
            # Xác nhận lỗi
            # ------------------------------------------------

            is_confirmed_error = (

                len(recent_detections)
                == voting_window

                and

                positive_count
                >= voting_required
            )


            # =================================================
            # FPS
            # =================================================

            fps_counter += 1

            elapsed = (
                time.time()
                - fps_start_time
            )

            if elapsed >= 1:

                fps = fps_counter / elapsed

                fps_counter = 0

                fps_start_time = time.time()


            # =================================================
            # HIỂN THỊ
            # =================================================

            display_frame = annotated_frame.copy()


            # ------------------------------------------------
            # Trạng thái
            # ------------------------------------------------

            if is_confirmed_error:

                status_text = "SPAGHETTI DETECTED"

                status_color = (0, 0, 255)

            elif detected:

                status_text = "POSSIBLE SPAGHETTI"

                status_color = (0, 165, 255)

            else:

                status_text = "PRINTING NORMAL"

                status_color = (0, 255, 0)


            # ------------------------------------------------
            # Status
            # ------------------------------------------------

            cv2.putText(
                display_frame,
                status_text,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                status_color,
                2
            )


            # ------------------------------------------------
            # Confidence
            # ------------------------------------------------

            cv2.putText(
                display_frame,
                f"Confidence: {confidence:.2f}",
                (20, 75),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )


            # ------------------------------------------------
            # Voting
            # ------------------------------------------------

            cv2.putText(
                display_frame,
                f"Voting: {positive_count}/{voting_window}",
                (20, 110),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )


            # ------------------------------------------------
            # FPS
            # ------------------------------------------------

            cv2.putText(
                display_frame,
                f"FPS: {fps:.1f}",
                (20, 145),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 255),
                2
            )


            # =================================================
            # HIỂN THỊ CAMERA
            # =================================================

            cv2.imshow(
                "3D Printer - Spaghetti Detector",
                display_frame
            )


            # =================================================
            # IN RA TERMINAL
            # =================================================

            print(
                f"[{time.strftime('%H:%M:%S')}] "
                f"Detected={detected} | "
                f"Confidence={confidence:.2f} | "
                f"Voting={positive_count}/{voting_window} | "
                f"Status={status_text}"
            )


            # =================================================
            # THOÁT
            # =================================================

            key = cv2.waitKey(1) & 0xFF

            if key == ord("q") or key == 27:

                break


            # =================================================
            # DELAY
            # =================================================

            if capture_interval > 0:

                time.sleep(capture_interval)


    except KeyboardInterrupt:

        print()
        print("Đã dừng chương trình.")


    finally:

        cap.release()

        cv2.destroyAllWindows()

        print("Camera đã được giải phóng.")


# ============================================================
# CHẠY
# ============================================================

if __name__ == "__main__":
    main()

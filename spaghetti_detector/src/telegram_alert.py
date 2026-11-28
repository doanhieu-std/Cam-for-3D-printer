"""
MODULE: Gửi cảnh báo qua Telegram
-----------------------------------
File này không chạy trực tiếp - nó được Bước 5 (5_detect_realtime.py) gọi
đến để gửi tin nhắn cảnh báo khi phát hiện lỗi spaghetti.

CÁCH TẠO TELEGRAM BOT (chỉ cần làm 1 lần):
1. Mở Telegram, tìm kiếm tài khoản "@BotFather"
2. Gửi lệnh: /newbot
3. Đặt tên cho bot của bạn (ví dụ: "May In 3D Cua Toi")
4. Đặt username cho bot (phải kết thúc bằng "bot", ví dụ: "myprintbot_bot")
5. BotFather sẽ trả về 1 đoạn TOKEN dạng: "123456789:ABCdefGhIJKlmNoPQRstuVWXyz"
   -> Copy token này vào config.yaml (telegram_bot_token)
6. Tìm kiếm bot bạn vừa tạo trên Telegram (theo username đã đặt), nhấn Start
7. Để lấy CHAT ID của bạn:
   - Gửi bất kỳ tin nhắn nào cho bot của bạn
   - Mở trình duyệt, truy cập:
     https://api.telegram.org/bot<TOKEN_CUA_BAN>/getUpdates
     (thay <TOKEN_CUA_BAN> bằng token thật ở bước 5)
   - Tìm giá trị "chat":{"id": XXXXXXXXX} trong kết quả trả về
   - Copy số đó vào config.yaml (telegram_chat_id)
"""

import requests


def send_telegram_message(bot_token: str, chat_id: str, message: str) -> bool:
    """
    Gửi 1 tin nhắn văn bản đơn giản qua Telegram Bot.

    Trả về True nếu gửi thành công, False nếu thất bại.
    """
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message}

    try:
        response = requests.post(url, data=payload, timeout=10)
        if response.status_code == 200:
            return True
        else:
            print(f"Lỗi gửi Telegram: mã trạng thái {response.status_code} - {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"Lỗi kết nối khi gửi Telegram: {e}")
        return False


def send_telegram_photo(bot_token: str, chat_id: str, image_path: str, caption: str = "") -> bool:
    """
    Gửi 1 ảnh kèm chú thích qua Telegram Bot.
    Dùng để gửi kèm ảnh chụp được lúc phát hiện lỗi, giúp người dùng
    nhìn thấy ngay tình trạng lỗi mà không cần chạy ra kiểm tra máy in.
    """
    url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"

    try:
        with open(image_path, "rb") as photo_file:
            files = {"photo": photo_file}
            payload = {"chat_id": chat_id, "caption": caption}
            response = requests.post(url, data=payload, files=files, timeout=15)
        if response.status_code == 200:
            return True
        else:
            print(f"Lỗi gửi ảnh Telegram: mã trạng thái {response.status_code} - {response.text}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"Lỗi kết nối khi gửi ảnh Telegram: {e}")
        return False

# ALIEN HUNTER – ABANDONED SPACE STATION

Game hành động khoa học viễn tưởng 2D bằng **Python + Pygame + OpenCV + MediaPipe** (Hands & Tasks Object Detector), lấy bối cảnh năm 2158 trên một trạm nghiên cứu không gian bị bỏ hoang và xâm nhập bởi sinh vật ngoài hành tinh.

## Tính năng chính
- **Giao diện Sci-Fi 3 khu vực (`1360 × 760` chuẩn 16:9)**:
  - **Bên trái**: Minimap thời gian thực đọc trực tiếp từ bản đồ gameplay, chú thích, trạng thái MediaPipe 2 tay, nút `AI Scanner [O]` & `Medkit [M]`.
  - **Ở giữa**: Khu vực gameplay chính rộng thoáng, thanh HP gọn phía trên, khung Webcam MediaPipe ở góc dưới phải (`[V]` đổi góc/ẩn).
  - **Bên phải**: Bảng nhiệm vụ, thanh tiến độ hoàn thành màn, kho 7 vật phẩm nhiệm vụ & danh sách 4 phi hành đoàn hỗ trợ.
- **Điều khiển MediaPipe hai bàn tay độc lập (phân biệt theo `handedness`)**:
  - **Tay trái — Giơ 1 ngón trỏ (4 ngón gập)**: Di chuyển 8 hướng mượt theo delta time (`PLAYER_MOVE_SPEED`).
  - **Tay trái — Giơ đủ 5 ngón**: Nhặt 1 vật phẩm gần nhân vật (báo `KHÔNG CÓ VẬT PHẨM GẦN BẠN` nếu không có đồ gần).
  - **Tay phải — Giơ đủ 5 ngón**: Bắn súng Plasma liên tục (có Muzzle Flash, đạn lõi Cyan + vệt sáng, tia điện & nhấp nháy khi trúng quái, tan biến năng lượng).
  - **Tay phải `< 5` ngón / rời camera**: Ngừng bắn ngay lập tức.
  - **Dự phòng bàn phím**: `WASD`/Mũi tên di chuyển, `SPACE` bắn Plasma, `E`/`F` mở cửa & giải cứu, `O`/`TAB` mở AI Scanner, `M` dùng Medical Kit, `H` gọi Medical Officer, `F11` toàn màn hình.
- **AI Scanner nhận diện đồ vật thật (`models/efficientdet_lite0.tflite`)**: Quét vật thể COCO đời thực qua camera, xác nhận thủ công `[ENTER]`, có nút thử quét lại `[R]` và chống cộng vô hạn.
- **3 Bản đồ thực tế riêng biệt (`32 × 22` ô tilemap)** với tường, hành lang, cửa thường, cửa khóa, vật cản và va chạm:
  1. **MAP 1 – RESEARCH LABORATORY** (*Khu Nghiên Cứu Bỏ Hoang*)
  2. **MAP 2 – POWER CONTROL** (*Khu Năng Lượng*)
  3. **MAP 3 – COMMAND CENTER** (*Trung Tâm Điều Khiển*)
- **3 Loại quái vật riêng biệt**: `Alien Grunt`, `Alien Runner`, `Alien Tank` (mỗi loại có sprite 3D Sci-Fi + 4 bộ animation `move`, `attack`, `hit`, `death`).
- **4 Phi hành đoàn hỗ trợ thực tế (lưu tiến trình qua các màn)**: `Security Officer`, `Medical Officer`, `Engineer`, `Scientist`.
- **Cấu hình `EASY_MODE_CONFIG` tập trung** trong `game/config.py` & màn hình `GAME OVER` có nút `RETRY` / `MAIN MENU`.

## Cài đặt & Chạy game

```powershell
# Khuyến nghị Python 3.11
python -m venv .venv311
.\.venv311\Scripts\Activate.ps1
pip install -r requirements.txt

# Chạy game
python ke_san_alien.py
```

Hoặc chạy trực tiếp bằng venv có sẵn:
```powershell
& D:\MediaPipe\.venv311\Scripts\python.exe D:\MediaPipe\ke_san_alien.py
```

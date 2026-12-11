cd D:\GAME_NongTrai\Backend
docker compose up -d --wait --wait-timeout 1200
Invoke-RestMethod http://127.0.0.1:8000/health

# Crop Harvest trên Windows và Docker

Mở `CHAY_GAME.bat` để chơi và dùng trợ lý offline đi kèm bản Windows. Docker chạy backend FastAPI và Ollama cho chế độ **AI qua PC** hoặc kết nối Adafruit IO.

## Khởi động backend

Mở Docker Desktop ở chế độ Linux containers. Mở PowerShell trong thư mục `Backend` và chạy:

```powershell
Copy-Item .env.example .env
notepad .env
```

Đổi `FARM_PAIRING_KEY` thành mã tự chọn. Điền tài khoản và khóa Adafruit nếu dùng cloud. Nếu đang có file `.env`, mở file hiện có và giữ các giá trị đã cấu hình.

```powershell
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 1200
docker compose ps
Invoke-RestMethod http://127.0.0.1:8000/health
```

Lần đầu Compose tải các image và model Qwen3 từ Internet. Model Ollama nằm trong volume của Docker. API sẵn sàng khi `model_ready` là `true`.

Nếu đã tải file `CropHarvest-Docker-Images-c83fff9.tar` bằng Git LFS, có thể nạp hai image có sẵn và chỉ tải model Qwen3 ở lần chạy đầu:

```powershell
docker image load -i ../DongGoi/CropHarvest-Docker-Images-c83fff9.tar
docker compose up -d --no-build --pull never --wait --wait-timeout 1200
```

Trên máy đã cấu hình Adafruit IO, `mqtt_connected: true` tại `/health` xác nhận backend kết nối MQTT.

Trong game, nhấn **C → AI / Cloud**, nhập `http://127.0.0.1:8000` và mã đã đặt, rồi chọn **AI qua PC**. Nếu dùng điện thoại cùng mạng, đặt `FARM_DOCKER_BIND=0.0.0.0` trong `.env`, chạy lại Compose và dùng địa chỉ IP của máy Windows. Chỉ mở cổng 8000 cho mạng riêng mà bạn tin cậy.

Chạy `docker compose down` từ thư mục `Backend` để dừng dịch vụ. Volume model vẫn được giữ cho lần chạy sau.

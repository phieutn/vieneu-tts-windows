# 🦜 VieNeu-TTS cho Windows — cài bằng 2 cú nhấp đúp

Giọng đọc AI **tiếng Việt** tự nhiên, **miễn phí**, **chạy offline ngay trên máy bạn**. Không cần biết code, không cần card đồ họa.

Bộ cài này dùng mô hình mã nguồn mở [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) (v3 Turbo, 25 giọng có sẵn).

> 🎬 Video hướng dẫn: kênh YouTube **Tech Dễ Hiểu**

## Cần chuẩn bị

- Laptop hoặc PC chạy **Windows 10/11 (64-bit)**
- **Không cần GPU**: chạy bằng CPU
- RAM từ 8 GB trở lên (khuyên dùng)
- Ổ cứng trống khoảng **3 GB**
- Có Internet **ở lần cài đầu tiên**. Sau đó dùng offline.

## Cách cài (3 bước)

1. Bấm nút xanh **Code** → **Download ZIP**, rồi giải nén (chuột phải → *Extract All*) vào ổ nào cũng được, ví dụ `D:\` hoặc `E:\`.
   - Mẹo: nên đặt ở đường dẫn **ngắn, không dấu**, ví dụ `D:\vieneu-tts-windows-main`.
2. Nhấp đúp **`1_CAI_DAT.bat`** và chờ đến khi hiện chữ **CÀI ĐẶT XONG!** (5–15 phút tùy mạng).
   - Nếu Windows hỏi **"Open File – Security Warning"**: bấm **Run**. Nếu hiện **"Windows protected your PC"**: bấm **More info** → **Run anyway**. Cảnh báo này xuất hiện với mọi file tải từ mạng; toàn bộ code nằm công khai trong repo này để bạn tự kiểm tra.
3. Nhấp đúp **`2_MO_VIENEU.bat`**. Trình duyệt sẽ tự mở giao diện VieNeu:
   - Dán văn bản → chọn giọng → bấm **TẠO GIỌNG ĐỌC** → nghe và tải file về.
   - File giọng cũng tự lưu trong thư mục `giong_da_tao`.
   - Có **thanh chỉnh tốc độ** (0,7x – 1,5x) và nút chèn hiệu ứng **cười, thở dài, e hèm** (tính năng thử nghiệm của VieNeu).
   - **🎤 Tạo giọng của riêng bạn:** chọn "Giọng mẫu của tôi", ghi âm bằng micro hoặc tải lên 3–8 giây giọng nói, AI sẽ đọc bằng giọng đó. *Chỉ dùng giọng của bạn hoặc người đã đồng ý.*
   - Mỗi lần tối đa **10.000 ký tự** (khoảng 8 phút âm thanh). Văn bản dài thì chia nhỏ ra.
   - **Giữ cửa sổ đen mở** trong lúc dùng. Đóng nó khi muốn tắt.

## Gỡ cài đặt

Chỉ cần **xóa thư mục** đã giải nén. Bộ cài **không cài gì vào Windows**: Python, thư viện và mô hình giọng đều nằm trong thư mục `tools`.

## Bộ cài làm gì?

| Bước | Việc làm |
|---|---|
| 1 | Tải [uv](https://github.com/astral-sh/uv) (công cụ cài Python mã nguồn mở) vào `tools\uv` |
| 2 | Tải Python 3.12 riêng vào `tools\python`, tạo môi trường `tools\venv` |
| 3 | Cài gói `vieneu` và `msvc-runtime` từ PyPI |
| 4 | Tự sửa lỗi crash trên máy có Visual C++ Runtime cũ (dùng DLL mới trong `tools\venv`, không đụng vào Windows) |
| 5 | Tải mô hình giọng (~600 MB) vào `tools\models` và tạo thử file `giong_thu.wav` |

`2_MO_VIENEU.bat` chạy giao diện web đơn giản (`scripts\giao_dien.py`) tại `http://127.0.0.1:7860`, **chỉ trong máy bạn**, không mở ra Internet.

## Gặp lỗi?

Chụp màn hình cửa sổ báo lỗi và để lại bình luận dưới video, hoặc mở **Issue** trong repo này.

## Ghi công

- Mô hình và thư viện: [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) của Phạm Nguyễn Ngọc Bảo. Vui lòng xem và tuân thủ giấy phép của VieNeu-TTS khi sử dụng giọng đọc.
- [uv](https://github.com/astral-sh/uv) của Astral, [msvc-runtime](https://pypi.org/project/msvc-runtime/) của Christoph Gohlke.
- Bộ cài (các file `.bat` và `scripts`) phát hành theo giấy phép MIT.

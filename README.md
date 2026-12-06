# 🎙️ Giọng Đọc AI tiếng Việt cho Windows — cài bằng 2 cú nhấp đúp

Giọng đọc AI **tiếng Việt** tự nhiên, **miễn phí**, **chạy offline ngay trên máy bạn**. Không cần biết code, không cần card đồ họa.

Bộ cài và giao diện do kênh **Tech Dễ Hiểu** làm, dùng mô hình mã nguồn mở [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) (v3 Turbo, 25 giọng có sẵn).

> 🎬 Video hướng dẫn: kênh YouTube **Tech Dễ Hiểu**

> 📄 Sau khi giải nén, mở file **`HUONG_DAN.html`** (nhấp đúp) để xem hướng dẫn có sẵn nút **Copy** cho link, địa chỉ và văn bản mẫu.

## Cần chuẩn bị

- Laptop hoặc PC chạy **Windows 10/11 (64-bit)**
- **Không cần GPU**: chạy bằng CPU
- RAM từ 8 GB trở lên (khuyên dùng)
- Ổ cứng trống khoảng **3 GB** (sau khi cài, thư mục nặng khoảng 1,5 GB)
- Có Internet **ở lần cài đầu tiên** (bộ cài tự tải Python, thư viện và mô hình giọng). Sau đó dùng **offline**.

## Cách cài (3 bước)

1. Bấm nút xanh **Code** → **Download ZIP**, rồi **giải nén** (chuột phải → *Extract All*) vào ổ nào cũng được, ví dụ `D:\`.
   - Mẹo: nên đặt ở đường dẫn **ngắn, không dấu**, ví dụ `D:\vieneu-tts-windows-main`.
   - ⚠️ Phải giải nén trước. Nếu mở file `.bat` ngay trong file ZIP, cửa sổ đen sẽ báo **"BẠN CHƯA GIẢI NÉN!"**.
2. Nhấp đúp **`1_CAI_DAT.bat`** và chờ (5–15 phút tùy mạng).
   - Nếu Windows hỏi **"Open File – Security Warning"**: bấm **Run**. Nếu hiện **"Windows protected your PC"**: bấm **More info** → **Run anyway**. Cảnh báo này xuất hiện với mọi file tải từ mạng; toàn bộ code nằm công khai trong repo này để bạn tự kiểm tra.
   - Cài xong, bộ cài **tự mở app** trong trình duyệt và tạo biểu tượng **"Giọng Đọc AI"** ngoài Desktop.
3. Những lần sau: nhấp đúp biểu tượng **"Giọng Đọc AI"** ngoài Desktop (hoặc file **`2_MO_VIENEU.bat`**).
   - Hiện ô nhỏ **"Đang khởi động…"** trong lúc nạp mô hình (20–60 giây), rồi **trình duyệt mặc định** (Chrome, Edge, Cốc Cốc, Firefox…) tự mở app. Không có cửa sổ đen.
   - App chạy ngầm cả khi bạn đóng tab trình duyệt. Nhấp đúp biểu tượng lần nữa là mở lại tab, không tốn thời gian chờ.
   - Muốn tắt hẳn: bấm nút **Tắt app** ở cuối trang.
   - Nếu có lỗi, sẽ hiện hộp thông báo của Windows kèm địa chỉ **`http://127.0.0.1:7860`** để bạn dán vào trình duyệt.

## Cách dùng

**Tab 🎙️ Tạo giọng**
- Dán văn bản → chọn **giọng**, **tốc độ** (0,7x – 1,5x), **định dạng** (wav/mp3) → bấm **Tạo giọng**.
- Nút **Thử nhanh** (Tin tức, Kể chuyện, Quảng cáo, Hướng dẫn) điền sẵn văn mẫu và chọn giọng hợp.
- Nút chèn hiệu ứng **cười, thở dài, e hèm** (tính năng thử nghiệm của VieNeu).
- Không giới hạn ký tự (khuyến nghị dưới **10.000 ký tự** mỗi lần nếu máy cấu hình yếu).
- Mục **Giọng đã tạo**: nghe lại, tải về, xóa (file vào Thùng rác), mở thư mục `giong_da_tao`.

**Tab 🎤 Giọng của tôi (clone giọng)**
1. Tải file (.wav, .mp3, .m4a…) hoặc **ghi âm** 3–8 giây giọng nói rõ ràng.
2. Đặt **tên giọng** rồi bấm **Lưu giọng** (hoặc nhấn Enter).
3. Bấm **Dùng giọng này** → app chuyển sang tab Tạo giọng và chọn sẵn giọng đó.
- Giọng đã lưu nằm trong thư mục `giong_cua_toi`, tắt app mở lại vẫn còn. Giọng mẫu **chỉ lưu trên máy bạn**.
- *Chỉ dùng giọng của bạn hoặc người đã đồng ý.*

## Gỡ cài đặt

**Xóa thư mục** đã giải nén và **xóa biểu tượng "Giọng Đọc AI"** ngoài Desktop là xong. Bộ cài **không cài gì vào Windows**: Python, thư viện và mô hình giọng đều nằm trong thư mục `tools`.

## Bộ cài làm gì?

| Bước | Việc làm |
|---|---|
| 1 | Tải [uv](https://github.com/astral-sh/uv) (công cụ cài Python mã nguồn mở) vào `tools\uv` |
| 2 | Tải Python 3.12 riêng vào `tools\python`, tạo môi trường `tools\venv` |
| 3 | Cài các gói `vieneu`, `msvc-runtime`, `av`, `send2trash` từ PyPI |
| 4 | Tự sửa lỗi crash trên máy có Visual C++ Runtime cũ (dùng DLL mới trong `tools\venv`, không đụng vào Windows) |
| 5 | Tải mô hình giọng (~600 MB) vào `tools\models` và tạo thử file `giong_thu.wav` |
| 6 | Tạo biểu tượng "Giọng Đọc AI" ngoài Desktop, rồi mở app |

App chạy giao diện web (`scripts\giao_dien.py`, mở bằng `scripts\khoi_dong.py`) tại `http://127.0.0.1:7860`, **chỉ trong máy bạn**, không mở ra Internet. Nhật ký lỗi nằm ở `tools\nhat_ky.txt`.

## Gặp lỗi?

Chụp màn hình cửa sổ báo lỗi và để lại bình luận dưới video, hoặc mở **Issue** trong repo này.

## Ghi công

- Mô hình và thư viện: [VieNeu-TTS](https://github.com/pnnbao97/VieNeu-TTS) của Phạm Nguyễn Ngọc Bảo. Vui lòng xem và tuân thủ giấy phép của VieNeu-TTS khi sử dụng giọng đọc.
- [uv](https://github.com/astral-sh/uv) của Astral, [msvc-runtime](https://pypi.org/project/msvc-runtime/) của Christoph Gohlke, [PyAV](https://github.com/PyAV-Org/PyAV), [Send2Trash](https://github.com/arsenetar/send2trash), [Gradio](https://github.com/gradio-app/gradio).
- Icon nét mảnh theo phong cách [Lucide](https://lucide.dev) (giấy phép ISC).
- Bộ cài và giao diện (các file `.bat` và `scripts`) phát hành theo giấy phép MIT.

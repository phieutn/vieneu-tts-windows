from vieneu import Vieneu

tts = Vieneu()
audio = tts.infer("Cài đặt thành công. Chúc bạn sử dụng vui vẻ!", voice="Hải Đăng")
tts.save(audio, "giong_thu.wav")
print("        OK - đã tạo file giong_thu.wav")

# Tai san phan "tao giong cua rieng ban" (nhan ban giong) de sau nay dung offline
try:
    tts.infer("Thử tạo giọng riêng.", ref_audio="giong_thu.wav", denoise=True)
    print("        OK - đã sẵn sàng tính năng tạo giọng của riêng bạn")
except Exception as loi:
    print("        Lưu ý: chưa tải được phần tạo giọng riêng, sẽ thử lại khi dùng:", loi)

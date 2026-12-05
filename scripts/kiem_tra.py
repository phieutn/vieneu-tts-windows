from vieneu import Vieneu

tts = Vieneu()
audio = tts.infer("Cài đặt thành công. Chúc bạn sử dụng vui vẻ!", voice="Hải Đăng")
tts.save(audio, "giong_thu.wav")
print("        OK - đã tạo file giong_thu.wav")

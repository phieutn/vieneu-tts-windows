# Giao dien don gian cho VieNeu-TTS - kenh Tech De Hieu
import os
import re
import time

import numpy as np
import soundfile as sf
import gradio as gr
from vieneu import Vieneu

THU_MUC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THU_MUC_LUU = os.path.join(THU_MUC, "giong_da_tao")
os.makedirs(THU_MUC_LUU, exist_ok=True)
TAN_SO = 48000

print("Đang nạp mô hình giọng, chờ chút...")
tts = Vieneu()
GIONG = tts.list_preset_voices()
TEN_GIONG = [ten for ten, _ in GIONG]
MA_GIONG = dict(GIONG)
MAC_DINH = next((ten for ten, ma in GIONG if ma == "Hải Đăng"), TEN_GIONG[0])


def chia_doan(van_ban, toi_da=220):
    cau = [c.strip() for c in re.split(r"(?<=[.!?…])\s+|\n+", van_ban) if c.strip()]
    doan, hien_tai = [], ""
    for c in cau:
        if hien_tai and len(hien_tai) + len(c) + 1 > toi_da:
            doan.append(hien_tai)
            hien_tai = c
        else:
            hien_tai = (hien_tai + " " + c).strip()
    if hien_tai:
        doan.append(hien_tai)
    return doan


def tao_giong(van_ban, ten_giong, progress=gr.Progress()):
    van_ban = (van_ban or "").strip()
    if not van_ban:
        raise gr.Error("Bạn chưa nhập văn bản.")
    cac_doan = chia_doan(van_ban)
    nghi = np.zeros(int(TAN_SO * 0.25), dtype=np.float32)
    am_thanh = []
    for i, doan in enumerate(cac_doan):
        progress((i, len(cac_doan)), desc=f"Đang đọc đoạn {i + 1}/{len(cac_doan)}")
        a = np.asarray(tts.infer(doan, voice=MA_GIONG[ten_giong]), dtype=np.float32).reshape(-1)
        am_thanh += [a, nghi]
    ten_file = time.strftime("giong_%Y%m%d_%H%M%S.wav")
    duong_dan = os.path.join(THU_MUC_LUU, ten_file)
    sf.write(duong_dan, np.concatenate(am_thanh), TAN_SO)
    return duong_dan, f"✅ Xong! File đã lưu trong thư mục **giong_da_tao** ({ten_file})"


KIEU_CHU = """<style>
.gradio-container { max-width: 1100px !important; margin: 0 auto !important; }
.gradio-container, .gradio-container p, .gradio-container span, .gradio-container label, .gradio-container input { font-size: 20px !important; }
.gradio-container textarea { font-size: 22px !important; line-height: 1.5 !important; }
.gradio-container h1 { font-size: 38px !important; }
.gradio-container button { font-size: 22px !important; }
</style>"""

with gr.Blocks(title="VieNeu-TTS - Giọng đọc AI tiếng Việt") as app:
    gr.HTML(KIEU_CHU)
    gr.Markdown(
        "# 🦜 Giọng đọc AI tiếng Việt - VieNeu-TTS\n"
        "Miễn phí · Chạy offline ngay trên máy bạn · Bộ cài của kênh **Tech Dễ Hiểu**"
    )
    o_van_ban = gr.Textbox(
        label="① Dán văn bản cần đọc vào đây",
        lines=7,
        value="Xin chào các bạn! Đây là giọng đọc AI tiếng Việt hoàn toàn miễn phí, chạy ngay trên máy tính của mình.",
    )
    o_giong = gr.Dropdown(TEN_GIONG, value=MAC_DINH, label="② Chọn giọng đọc (25 giọng: Bắc, Trung, Nam)")
    nut = gr.Button("③ 🎙️ TẠO GIỌNG ĐỌC", variant="primary", size="lg")
    o_ket_qua = gr.Audio(label="④ Kết quả: bấm ▶ để nghe, bấm ⬇ để tải về", type="filepath")
    o_thong_bao = gr.Markdown()
    nut.click(tao_giong, [o_van_ban, o_giong], [o_ket_qua, o_thong_bao])

if __name__ == "__main__":
    print("Giao diện đã sẵn sàng. Trình duyệt sẽ tự mở.")
    app.queue().launch(server_name="127.0.0.1", server_port=7860, inbrowser=True, share=False)

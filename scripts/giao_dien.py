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
TOI_DA_KY_TU = 10000
KY_TU_MOI_GIAY = 20  # uoc tinh toc do doc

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


def doi_toc_do(am_thanh, toc_do):
    if abs(toc_do - 1.0) < 0.01:
        return am_thanh
    import librosa  # chi nap khi can
    return librosa.effects.time_stretch(am_thanh, rate=float(toc_do)).astype(np.float32)


def dem_ky_tu(van_ban):
    n = len(van_ban or "")
    giay = int(n / KY_TU_MOI_GIAY)
    canh_bao = " ⚠️ **Quá dài, hãy chia nhỏ văn bản.**" if n > TOI_DA_KY_TU else ""
    return f"{n:,} / {TOI_DA_KY_TU:,} ký tự · khoảng {giay // 60} phút {giay % 60} giây âm thanh{canh_bao}".replace(",", ".")


CHE_DO_CO_SAN = "Giọng có sẵn (25 giọng)"
CHE_DO_CUA_TOI = "🎤 Giọng mẫu của tôi"


def kiem_tra_giong_mau(duong_dan):
    if not duong_dan:
        raise gr.Error("Bạn chưa ghi âm hoặc tải lên giọng mẫu (mục Tạo giọng của riêng bạn).")
    try:
        thong_tin = sf.info(duong_dan)
        do_dai = thong_tin.frames / thong_tin.samplerate
    except Exception:
        do_dai = None
    if do_dai is not None and do_dai < 2:
        raise gr.Error(f"Giọng mẫu chỉ dài {do_dai:.1f} giây, cần ít nhất 3 giây.")
    return duong_dan


def doc_mot_doan(doan, che_do, ten_giong, giong_mau):
    if che_do == CHE_DO_CUA_TOI:
        try:
            a = tts.infer(doan, ref_audio=giong_mau, denoise=True)
        except TypeError:
            a = tts.infer(doan, ref_audio=giong_mau)
    else:
        a = tts.infer(doan, voice=MA_GIONG[ten_giong])
    return np.asarray(a, dtype=np.float32).reshape(-1)


def tao_giong(van_ban, che_do, ten_giong, giong_mau, toc_do, progress=gr.Progress()):
    van_ban = (van_ban or "").strip()
    if not van_ban:
        raise gr.Error("Bạn chưa nhập văn bản.")
    if che_do == CHE_DO_CUA_TOI:
        giong_mau = kiem_tra_giong_mau(giong_mau)
    if len(van_ban) > TOI_DA_KY_TU:
        raise gr.Error(f"Văn bản dài {len(van_ban)} ký tự. Mỗi lần tối đa {TOI_DA_KY_TU} ký tự, hãy chia nhỏ ra nhé.")
    cac_doan = chia_doan(van_ban)
    nghi = np.zeros(int(TAN_SO * 0.25), dtype=np.float32)
    am_thanh = []
    bat_dau = time.time()
    for i, doan in enumerate(cac_doan):
        progress((i, len(cac_doan)), desc=f"Đang đọc đoạn {i + 1}/{len(cac_doan)}")
        a = doc_mot_doan(doan, che_do, ten_giong, giong_mau)
        am_thanh += [a, nghi]
    ket_qua = doi_toc_do(np.concatenate(am_thanh), toc_do)
    ten_file = time.strftime("giong_%Y%m%d_%H%M%S.wav")
    duong_dan = os.path.join(THU_MUC_LUU, ten_file)
    sf.write(duong_dan, ket_qua, TAN_SO)
    giay = len(ket_qua) / TAN_SO
    return duong_dan, (f"✅ Xong sau {time.time() - bat_dau:.0f} giây! Âm thanh dài {giay:.0f} giây, "
                       f"đã lưu trong thư mục **giong_da_tao** ({ten_file})")


KIEU_CHU = """<style>
.gradio-container { max-width: 1100px !important; margin: 0 auto !important; }
.gradio-container, .gradio-container p, .gradio-container span, .gradio-container label, .gradio-container input { font-size: 20px !important; }
.gradio-container textarea { font-size: 22px !important; line-height: 1.5 !important; }
.gradio-container h1 { font-size: 38px !important; }
.gradio-container button { font-size: 20px !important; }
#nut-tao { font-size: 24px !important; }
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
    o_dem = gr.Markdown(dem_ky_tu("Xin chào các bạn! Đây là giọng đọc AI tiếng Việt hoàn toàn miễn phí, chạy ngay trên máy tính của mình."))
    with gr.Row():
        nut_cuoi = gr.Button("😄 Chèn tiếng cười", size="sm")
        nut_tho_dai = gr.Button("😮‍💨 Chèn thở dài", size="sm")
        nut_e_hem = gr.Button("🗣️ Chèn e hèm", size="sm")
    gr.Markdown("<small>Hiệu ứng là tính năng thử nghiệm của VieNeu: có câu rất tự nhiên, có câu chưa. Hãy thử vài lần nhé!</small>")
    o_che_do = gr.Radio([CHE_DO_CO_SAN, CHE_DO_CUA_TOI], value=CHE_DO_CO_SAN, label="② Dùng giọng nào?")
    with gr.Row():
        o_giong = gr.Dropdown(TEN_GIONG, value=MAC_DINH, label="Chọn giọng có sẵn (Bắc, Trung, Nam)", scale=3)
        o_toc_do = gr.Slider(0.7, 1.5, value=1.0, step=0.05, label="Tốc độ đọc (1 = bình thường)", scale=2)
    with gr.Group(visible=False) as nhom_giong_mau:
        gr.Markdown(
            "### 🎤 Tạo giọng của riêng bạn\n"
            "Bấm **micro** để ghi âm, hoặc **tải file** (.wav, .mp3) lên. "
            "Nói rõ ràng **3–8 giây**, ở chỗ yên tĩnh. Giọng mẫu vui, buồn hay gằn giọng thì AI sẽ cố bắt chước theo sắc thái đó.\n\n"
            "<small>⚠️ Chỉ dùng giọng của bạn hoặc của người đã đồng ý. Không dùng để giả giọng người khác.</small>"
        )
        o_giong_mau = gr.Audio(sources=["microphone", "upload"], type="filepath", label="Giọng mẫu (3–8 giây)")
    nut = gr.Button("③ 🎙️ TẠO GIỌNG ĐỌC", variant="primary", size="lg", elem_id="nut-tao")
    o_ket_qua = gr.Audio(label="④ Kết quả: bấm ▶ để nghe, bấm ⬇ để tải về", type="filepath")
    o_thong_bao = gr.Markdown()

    o_van_ban.change(dem_ky_tu, o_van_ban, o_dem)
    nut_cuoi.click(lambda t: (t or "").rstrip() + " [cười] ", o_van_ban, o_van_ban)
    nut_tho_dai.click(lambda t: (t or "").rstrip() + " [thở dài] ", o_van_ban, o_van_ban)
    nut_e_hem.click(lambda t: (t or "").rstrip() + " [hắng giọng] ", o_van_ban, o_van_ban)
    o_che_do.change(lambda c: (gr.update(visible=c == CHE_DO_CO_SAN), gr.update(visible=c == CHE_DO_CUA_TOI)),
                    o_che_do, [o_giong, nhom_giong_mau])
    nut.click(tao_giong, [o_van_ban, o_che_do, o_giong, o_giong_mau, o_toc_do], [o_ket_qua, o_thong_bao])

if __name__ == "__main__":
    print("Giao diện đã sẵn sàng. Trình duyệt sẽ tự mở.")
    app.queue().launch(server_name="127.0.0.1", server_port=7860, inbrowser=True, share=False, allowed_paths=[THU_MUC_LUU])

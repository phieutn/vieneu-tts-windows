# VieNeu Studio - giao dien don gian cho VieNeu-TTS (kenh Tech De Hieu)
import os
import re
import sys
import tempfile
import time

import numpy as np
import soundfile as sf
import gradio as gr
from vieneu import Vieneu

THU_MUC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THU_MUC_LUU = os.path.join(THU_MUC, "giong_da_tao")
os.makedirs(THU_MUC_LUU, exist_ok=True)
THU_MUC_GIONG = os.path.join(THU_MUC, "giong_cua_toi")
os.makedirs(THU_MUC_GIONG, exist_ok=True)
TEP_GIONG = os.path.join(THU_MUC_GIONG, "danh_sach.json")
TAN_SO = 48000
KHUYEN_NGHI = 10000
KY_TU_MOI_GIAY = 20

print("Đang nạp mô hình giọng, chờ chút...")
tts = Vieneu()
GIONG = tts.list_preset_voices()
MA_GIONG = dict(GIONG)


def vung_mien(ten):
    phan = [x.strip() for x in ten.split("·")]
    return phan[1] if len(phan) > 1 else ""


THU_TU_VUNG = {"Nam": 0, "Bắc": 1, "Trung": 2}
DS_GIONG = [ten for ten, _ in sorted(GIONG, key=lambda g: (THU_TU_VUNG.get(vung_mien(g[0]), 3), not g[0].startswith("⭐")))]
MAC_DINH = next((ten for ten, ma in GIONG if ma == "Thùy Dung"),
                next((ten for ten in DS_GIONG if vung_mien(ten) == "Nam"), DS_GIONG[0]))
TIEN_TO = "🎤 "
TOC_DO = ["0.7x", "0.8x", "0.9x", "1.0x", "1.1x", "1.2x", "1.3x", "1.5x"]

VI_DU = {
    "📰 Tin tức": "Chào mừng quý vị đến với bản tin công nghệ hôm nay. Trí tuệ nhân tạo đang thay đổi cách chúng ta làm việc và học tập mỗi ngày.",
    "📖 Kể chuyện": "Ngày xửa ngày xưa, ở một ngôi làng nhỏ ven sông, có một cậu bé rất thích ngắm sao. Mỗi tối, cậu đều ngồi trên bờ đê và đếm từng ngôi sao một.",
    "📢 Quảng cáo": "Bạn muốn có giọng đọc chuyên nghiệp cho video của mình? Hãy thử ngay VieNeu, hoàn toàn miễn phí và chạy ngay trên máy tính của bạn!",
    "🎓 Hướng dẫn": "Bước một, mở thư mục vừa giải nén. Bước hai, nhấp đúp vào tệp cài đặt. Bước ba, chờ vài phút cho đến khi hoàn tất.",
}


# moi mau "Thu nhanh" di kem mot giong hop phong cach (uu tien mien Nam)
GIONG_THEO_MAU = {
    "📰 Tin tức": "Thùy Dung",
    "📖 Kể chuyện": "Thái Sơn",
    "📢 Quảng cáo": "Adam",
    "🎓 Hướng dẫn": "Thục Đoan",
}


def tim_giong_theo_ten(ten_nguoi):
    for nhan in DS_GIONG:
        if nhan.replace("⭐", "").strip().startswith(ten_nguoi + " —"):
            return nhan
    return None


# ---------- xu ly ----------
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


def chuan_hoa_giong_mau(duong_dan):
    """Doi m4a / aac / ogg / webm... sang wav de thu vien doc duoc."""
    try:
        sf.info(duong_dan)
        return duong_dan
    except Exception:
        pass
    try:
        import av
    except ImportError:
        raise gr.Error("Định dạng file này chưa đọc được. Hãy dùng file .wav hoặc .mp3, hoặc chạy lại 1_CAI_DAT.bat để cập nhật.")
    try:
        manh = []
        with av.open(duong_dan) as tep:
            bo_doi = av.AudioResampler(format="s16", layout="mono", rate=24000)
            for khung in tep.decode(audio=0):
                for k in bo_doi.resample(khung):
                    manh.append(k.to_ndarray().reshape(-1))
            for k in bo_doi.resample(None):
                manh.append(k.to_ndarray().reshape(-1))
        ra = os.path.join(tempfile.gettempdir(), f"vieneu_giong_mau_{int(time.time() * 1000)}.wav")
        sf.write(ra, np.concatenate(manh), 24000, subtype="PCM_16")
        return ra
    except Exception as loi:
        raise gr.Error(f"Không đọc được file giọng mẫu ({os.path.basename(duong_dan)}). Hãy thử file .wav hoặc .mp3.") from loi


def kiem_tra_giong_mau(duong_dan):
    if not duong_dan:
        raise gr.Error("Bạn chưa tải lên hoặc ghi âm giọng mẫu.")
    duong_dan = chuan_hoa_giong_mau(duong_dan)
    tt = sf.info(duong_dan)
    do_dai = tt.frames / tt.samplerate
    if do_dai < 2:
        raise gr.Error(f"Giọng mẫu chỉ dài {do_dai:.1f} giây, cần khoảng 3–8 giây.")
    return duong_dan


def doc_mot_doan(doan, ten_giong, giong_mau=None):
    if giong_mau:
        try:
            a = tts.infer(doan, ref_audio=giong_mau, denoise=True)
        except TypeError:
            a = tts.infer(doan, ref_audio=giong_mau)
    else:
        a = tts.infer(doan, voice=MA_GIONG[ten_giong])
    return np.asarray(a, dtype=np.float32).reshape(-1)


TEP_LICH_SU = os.path.join(THU_MUC_LUU, "lich_su.jsonl")


def luu_file(am_thanh, dinh_dang):
    goc = time.strftime("giong_%Y%m%d_%H%M%S")
    if dinh_dang == "mp3":
        duong_dan = os.path.join(THU_MUC_LUU, goc + ".mp3")
        try:
            sf.write(duong_dan, am_thanh, TAN_SO, format="MP3")
            return duong_dan
        except Exception:
            pass  # may khong ho tro mp3 -> luu wav
    duong_dan = os.path.join(THU_MUC_LUU, goc + ".wav")
    sf.write(duong_dan, am_thanh, TAN_SO)
    return duong_dan


def ghi_lich_su(ten_file, giong, toc_do, giay, van_ban):
    import json
    muc = {"file": ten_file, "luc": time.strftime("%H:%M %d/%m"), "giong": giong, "toc_do": toc_do,
           "giay": round(giay, 1), "chu": van_ban[:90]}
    with open(TEP_LICH_SU, "a", encoding="utf-8") as f:
        f.write(json.dumps(muc, ensure_ascii=False) + "\n")


MOI_TRANG = 5


def doc_tat_ca():
    """Tat ca ban da tao (moi nhat truoc), chi lay file con ton tai."""
    import json
    ds, da_co = [], set()
    if os.path.exists(TEP_LICH_SU):
        with open(TEP_LICH_SU, encoding="utf-8") as f:
            dong = f.readlines()
        for d in reversed(dong):
            try:
                m = json.loads(d)
            except Exception:
                continue
            ten = m.get("file", "")
            if ten in da_co or not os.path.exists(os.path.join(THU_MUC_LUU, ten)):
                continue
            da_co.add(ten)
            ds.append((ten, m))
    return ds


def the_mot_dong(ten, m, moi=False):
    import html
    from urllib.parse import quote
    url = "/gradio_api/file=" + quote(os.path.join(THU_MUC_LUU, ten).replace("\\", "/"))
    giay = m.get("giay")
    thoi_luong = f"{int(giay // 60)}:{int(giay % 60):02d}" if giay else ""
    mo_ta = " · ".join(x for x in [m.get("luc", ""), m.get("giong", ""), m.get("toc_do", ""),
                                    ten.rsplit(".", 1)[-1], thoi_luong] if x)
    chu = html.escape(m.get("chu", ""))
    nhan_moi = '<span class="nhan-moi">MỚI</span>' if moi else ""
    return (f'<div class="ls-dong{" ls-moi" if moi else ""}"><audio controls preload="none"{" autoplay" if moi else ""} src="{url}"></audio>'
            f'<div class="ls-chu"><div class="ls-mo-ta">{nhan_moi}{html.escape(mo_ta)}</div>'
            f'<div class="ls-van-ban">{"“" + chu + "…”" if chu else html.escape(ten)}</div></div>'
            f'<a class="ls-tai" href="{url}" download="{html.escape(ten)}" title="Tải về">{svg("tai", 14)}Tải về</a></div>')


def ve_trang(trang, moi=False):
    """Tra ve: trang, ds ten file tren trang, [html x5], [hien x5], nhan trang, nut truoc, nut sau, thong bao trong"""
    ds = doc_tat_ca()
    so_trang = max(1, (len(ds) + MOI_TRANG - 1) // MOI_TRANG)
    trang = min(max(1, int(trang or 1)), so_trang)
    phan = ds[(trang - 1) * MOI_TRANG: trang * MOI_TRANG]
    ra = [trang, [t for t, _ in phan]]
    for i in range(MOI_TRANG):
        if i < len(phan):
            ten, m = phan[i]
            ra.append(gr.update(value=the_mot_dong(ten, m, moi and trang == 1 and i == 0)))
            ra.append(gr.update(visible=True))
        else:
            ra.append(gr.update(value=""))
            ra.append(gr.update(visible=False))
    ra.append(f'<div class="trang-so">Trang {trang} / {so_trang} · {len(ds)} bản</div>' if ds else "")
    ra.append(gr.update(interactive=trang > 1, visible=bool(ds)))
    ra.append(gr.update(interactive=trang < so_trang, visible=bool(ds)))
    ra.append(gr.update(visible=not ds))
    ra.append(gr.update(visible=bool(ds)))
    return ra


def bo_vao_thung_rac(ten, thu_muc=THU_MUC_LUU):
    duong_dan = os.path.join(thu_muc, ten)
    if not os.path.exists(duong_dan):
        return
    try:
        from send2trash import send2trash
        send2trash(duong_dan)
    except Exception:
        thung = os.path.join(thu_muc, "_da_xoa")
        os.makedirs(thung, exist_ok=True)
        os.replace(duong_dan, os.path.join(thung, ten))


def cua_so_explorer(ten_thu_muc=None):
    """Danh sach cua so File Explorer dang hien (loc theo ten thu muc neu co)."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    ds = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def duyet(hwnd, _):
        lop = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(hwnd, lop, 64)
        if lop.value == "CabinetWClass" and user32.IsWindowVisible(hwnd):
            n = user32.GetWindowTextLengthW(hwnd)
            tieu_de = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, tieu_de, n + 1)
            t = tieu_de.value.lower()
            if ten_thu_muc is None or t == ten_thu_muc.lower() or t.startswith(ten_thu_muc.lower() + " -"):
                ds.append(hwnd)
        return True

    user32.EnumWindows(duyet, 0)
    return ds


def dua_len_truoc(hwnd):
    """Dua cua so len tren cung (Windows chan cua so tu chuong trinh chay an)."""
    import ctypes
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    fg = user32.GetForegroundWindow()
    luong_fg = user32.GetWindowThreadProcessId(fg, None)
    luong_minh = kernel32.GetCurrentThreadId()
    gan = luong_fg and luong_fg != luong_minh and user32.AttachThreadInput(luong_minh, luong_fg, True)
    try:
        user32.keybd_event(0x12, 0, 0, 0)  # nhan nhanh phim Alt de Windows cho phep doi cua so
        user32.keybd_event(0x12, 0, 2, 0)
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        # dat tam "luon tren cung" roi bo -> cua so noi len tren Chrome
        user32.SetWindowPos(hwnd, -1, 0, 0, 0, 0, 0x0003 | 0x0040)
        user32.SetWindowPos(hwnd, -2, 0, 0, 0, 0, 0x0003 | 0x0040)
        user32.BringWindowToTop(hwnd)
        return bool(user32.SetForegroundWindow(hwnd))
    finally:
        if gan:
            user32.AttachThreadInput(luong_minh, luong_fg, False)


def mo_thu_muc(duong_dan=THU_MUC_LUU):
    ten = os.path.basename(duong_dan)
    thong_bao = (f"Đã mở thư mục **{ten}**. Nếu không thấy cửa sổ, hãy bấm biểu tượng thư mục đang nháy dưới thanh taskbar."
                 f"<br><span style='font-size:13px;color:#6B7280'>Đường dẫn: {duong_dan}</span>")
    try:
        # 1) thu muc dang mo san -> chi dua len truoc, khong mo them
        co_san = cua_so_explorer(ten)
        if co_san:
            ok = dua_len_truoc(co_san[0])
            print(f"[mo_thu_muc] da mo san, dua len truoc: {ok}", file=sys.stderr, flush=True)
            return thong_bao
        # 2) chua mo -> nho cac cua so dang co, mo thu muc, cho dung cua so MOI roi dua len
        truoc_do = set(cua_so_explorer())
        import subprocess
        subprocess.Popen(["explorer", os.path.normpath(duong_dan)])
        het_gio = time.time() + 6
        while time.time() < het_gio:
            moi = [h for h in cua_so_explorer(ten) if h not in truoc_do]
            if moi:
                time.sleep(0.3)  # cho cua so ve xong
                ok = dua_len_truoc(moi[0])
                print(f"[mo_thu_muc] mo moi, dua len truoc: {ok}", file=sys.stderr, flush=True)
                return thong_bao
            time.sleep(0.15)
        print(f"[mo_thu_muc] khong thay cua so moi '{ten}'", file=sys.stderr, flush=True)
        return thong_bao
    except Exception as loi:
        print(f"[mo_thu_muc] loi: {loi!r}", file=sys.stderr, flush=True)
        try:
            os.startfile(duong_dan)
            return thong_bao
        except Exception:
            return f"⚠️ Không tự mở được thư mục. Bạn mở File Explorer và vào: `{duong_dan}`"


# ---------- giong cua toi ----------
def doc_giong_luu():
    """Danh sach giong da luu, moi nhat truoc, chi lay file con ton tai."""
    import json
    try:
        with open(TEP_GIONG, encoding="utf-8") as f:
            ds = json.load(f)
    except Exception:
        ds = []
    return [g for g in ds if os.path.exists(os.path.join(THU_MUC_GIONG, g.get("file", "")))]


def ghi_giong_luu(ds):
    import json
    with open(TEP_GIONG, "w", encoding="utf-8") as f:
        json.dump(ds, f, ensure_ascii=False, indent=1)


def tim_giong_luu(ten):
    return next((g for g in doc_giong_luu() if g["ten"] == ten), None)


def ds_lua_chon():
    return [TIEN_TO + g["ten"] for g in doc_giong_luu()] + DS_GIONG


def ten_ngan(ten_giong):
    if (ten_giong or "").startswith(TIEN_TO):
        return ten_giong
    return (ten_giong or "").split("—")[0].replace("⭐", "").strip()


def giong_mau_cua(ten_giong):
    """Tra ve duong dan giong mau neu la giong da luu, nguoc lai None."""
    if not (ten_giong or "").startswith(TIEN_TO):
        return None
    g = tim_giong_luu(ten_giong[len(TIEN_TO):])
    if not g:
        raise gr.Error("Không tìm thấy giọng này (có thể đã bị xóa). Hãy chọn giọng khác.")
    return os.path.join(THU_MUC_GIONG, g["file"])


def ten_file_an_toan(ten):
    import unicodedata
    t = unicodedata.normalize("NFD", ten.replace("đ", "d").replace("Đ", "D"))
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    t = re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")[:30] or "giong"
    return f"{t}_{time.strftime('%Y%m%d_%H%M%S')}.wav"


def luu_giong(am_thanh, ten):
    ten = (ten or "").strip()
    if not am_thanh:
        raise gr.Error("Bạn chưa tải lên hoặc ghi âm giọng mẫu.")
    if not ten:
        raise gr.Error("Bạn chưa đặt tên cho giọng.")
    if len(ten) > 40:
        raise gr.Error("Tên giọng dài quá, tối đa 40 ký tự.")
    if tim_giong_luu(ten):
        raise gr.Error(f"Đã có giọng tên “{ten}”. Hãy đặt tên khác.")
    duong_dan = kiem_tra_giong_mau(am_thanh)
    du_lieu, tan_so = sf.read(duong_dan, dtype="float32", always_2d=True)
    du_lieu = du_lieu.mean(axis=1)[: int(tan_so * 15)]  # giu toi da 15 giay
    ten_file = ten_file_an_toan(ten)
    sf.write(os.path.join(THU_MUC_GIONG, ten_file), du_lieu, tan_so, subtype="PCM_16")
    ds = doc_giong_luu()
    ds.insert(0, {"ten": ten, "file": ten_file, "luc": time.strftime("%H:%M %d/%m/%Y"),
                  "giay": round(len(du_lieu) / tan_so, 1)})
    ghi_giong_luu(ds)
    return ten


def xoa_giong(ten):
    ds = doc_giong_luu()
    con = []
    for g in ds:
        if g["ten"] == ten:
            bo_vao_thung_rac(g["file"], THU_MUC_GIONG)
        else:
            con.append(g)
    ghi_giong_luu(con)


def the_giong(g):
    import html
    from urllib.parse import quote
    url = "/gradio_api/file=" + quote(os.path.join(THU_MUC_GIONG, g["file"]).replace("\\", "/"))
    return (f'<div class="ls-dong gl-dong"><div class="gl-ten">🎤 {html.escape(g["ten"])}'
            f'<div class="ls-mo-ta">Lưu lúc {html.escape(g.get("luc", ""))} · mẫu {g.get("giay", 0):.0f} giây</div></div>'
            f'<audio controls preload="none" src="{url}"></audio></div>')


def tao_giong(van_ban, ten_giong, toc_do, dinh_dang, progress=gr.Progress()):
    van_ban = (van_ban or "").strip()
    if not van_ban:
        raise gr.Error("Bạn chưa nhập văn bản.")
    giong_mau = giong_mau_cua(ten_giong)
    cac_doan = chia_doan(van_ban)
    nghi = np.zeros(int(TAN_SO * 0.25), dtype=np.float32)
    am_thanh = []
    bat_dau = time.time()
    for i, doan in enumerate(cac_doan):
        progress((i, len(cac_doan)), desc=f"Đang đọc đoạn {i + 1}/{len(cac_doan)}")
        am_thanh += [doc_mot_doan(doan, ten_giong, giong_mau), nghi]
    ket_qua = doi_toc_do(np.concatenate(am_thanh), float(toc_do.rstrip("x")))
    duong_dan = luu_file(ket_qua, dinh_dang)
    giay = len(ket_qua) / TAN_SO
    ghi_lich_su(os.path.basename(duong_dan), ten_ngan(ten_giong), toc_do, giay, van_ban)
    return f"✅ Xong sau **{time.time() - bat_dau:.0f} giây** · đã lưu trong thư mục **giong_da_tao**"


def dem_ky_tu(van_ban):
    n = len(van_ban or "")
    giay = int(n / KY_TU_MOI_GIAY)
    vuot = n > KHUYEN_NGHI
    lop = "dem vuot" if vuot else "dem"
    dem = (f'<div class="dem-wrap"><div class="{lop}">{"⚠️ " if vuot else ""}{n:,} ký tự · ~{giay // 60}:{giay % 60:02d}</div>'.replace(",", ".")
           + '<div class="ghi-chu">Không giới hạn ký tự (khuyến nghị 10.000 nếu máy cấu hình yếu)</div></div>')
    canh_bao = gr.update(visible=vuot)
    return dem, canh_bao


def doc_bang(ten_giong):
    import html
    return f'<div class="doc-bang">Sẽ đọc bằng: <b>{html.escape(ten_ngan(ten_giong))}</b></div>'


_DO_DAI = {}
TT_CHUA = '<div class="clone-trang-thai">Chưa có giọng mẫu.</div>'


def trang_thai_mau(am_thanh, ten):
    """Cap nhat dong trang thai va nut Luu khi doi giong mau / ten."""
    co_ten = bool((ten or "").strip())
    if not am_thanh:
        return TT_CHUA, gr.update(interactive=False)
    try:
        if am_thanh not in _DO_DAI:
            tt = sf.info(chuan_hoa_giong_mau(am_thanh))
            _DO_DAI[am_thanh] = tt.frames / tt.samplerate
        giay = _DO_DAI[am_thanh]
    except Exception:
        return '<div class="clone-trang-thai loi">⚠️ Không đọc được file này. Hãy thử file .wav hoặc .mp3.</div>', gr.update(interactive=False)
    if giay < 2:
        return f'<div class="clone-trang-thai loi">⚠️ Giọng mẫu chỉ dài {giay:.1f} giây, cần khoảng 3–8 giây.</div>', gr.update(interactive=False)
    if not co_ten:
        return f'<div class="clone-trang-thai">✅ Đã có giọng mẫu ({giay:.0f} giây). Nghe lại, rồi <b>đặt tên</b> ở bước ②.</div>', gr.update(interactive=False)
    return f'<div class="clone-trang-thai co">✅ Sẵn sàng. Bấm <b>Lưu giọng</b> (hoặc nhấn Enter).</div>', gr.update(interactive=True)


# ---------- icon net manh (kieu Lucide) ----------
ICON = {
    "mic": '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>',
    "luu": '<circle cx="12" cy="12" r="10"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "song": '<path d="M2 10v3"/><path d="M6 6v11"/><path d="M10 3v18"/><path d="M14 8v7"/><path d="M18 5v13"/><path d="M22 10v3"/>',
    "nguoi": '<circle cx="12" cy="8" r="5"/><path d="M20 21a8 8 0 0 0-16 0"/>',
    "dong-ho": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "thu-muc": '<path d="m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2"/>',
    "xoa": '<path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><path d="M10 11v6"/><path d="M14 11v6"/>',
    "tai": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
    "tai-nghe": '<path d="M3 14h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a9 9 0 0 1 18 0v7a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3"/>',
    "them": '<circle cx="12" cy="12" r="10"/><path d="M8 12h8"/><path d="M12 8v8"/>',
    "nguon": '<path d="M12 2v10"/><path d="M18.4 6.6a9 9 0 1 1-12.77.04"/>',
    "dung": '<circle cx="12" cy="12" r="10"/><path d="m10 8 6 4-6 4Z"/>',
}


def svg(ten, co=18, lop="ic-svg"):
    return (f'<svg class="{lop}" width="{co}" height="{co}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[ten]}</svg>')


def css_icon():
    """Moi lop .ic-<ten> se co icon ve bang mask, cung mau voi chu."""
    from urllib.parse import quote
    dong = []
    for ten, ve in ICON.items():
        ma = quote(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="black" stroke-width="2" '
                   f'stroke-linecap="round" stroke-linejoin="round">{ve}</svg>')
        dong.append(f'.ic-{ten}::before, .lb-{ten} [data-testid="block-info"]::before '
                    f'{{ -webkit-mask-image: url("data:image/svg+xml,{ma}"); mask-image: url("data:image/svg+xml,{ma}"); }}')
        dong.append(f':root {{ --ic-{ten}: url("data:image/svg+xml,{ma}"); }}')
    return "\n".join(dong)


# ---------- giao dien ----------
CSS = css_icon() + """
:root, .dark {
  --cam: #E8590C; --cam-dam: #C2410C; --cam-nhat: #FFF4EC;
  --ngoc: #0F766E; --chu: #1F2937; --chu-phu: #6B7280; --vien: #E5E7EB;
}
html, body, gradio-app, .gradio-container, .main, .app { background: #F7F5F2 !important; }
.gradio-container { width: 100% !important; max-width: 1120px !important; margin: 0 auto !important; font-size: 16px; color: var(--chu); }
footer { display: none !important; }

/* dau trang */
.dau-trang { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;
  background: linear-gradient(120deg, #0F766E 0%, #115E59 55%, #E8590C 140%); color: #fff;
  border-radius: 16px; padding: 18px 24px; margin-bottom: 4px; }
.dau-trang, .dau-trang * { color: #fff !important; }
.dau-trang .ten { font-size: 26px; font-weight: 700; letter-spacing: .2px; }
.dau-trang .ten small { font-size: 15px; font-weight: 500; opacity: .95; margin-left: 8px; }
.dau-trang .nhan span { display: inline-block; background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.35);
  border-radius: 999px; padding: 4px 12px; margin-left: 6px; font-size: 14px; }

/* the (card) */
.the { background: #fff !important; border: 1px solid var(--vien) !important; border-radius: 16px !important;
  padding: 16px 18px !important; box-shadow: 0 1px 3px rgba(0,0,0,.05) !important; gap: 10px !important; }
.tieu-de-the { font-size: 13px; font-weight: 700; color: var(--chu-phu); text-transform: uppercase; letter-spacing: .6px; }

/* thanh cong cu */
.thanh-cong-cu { align-items: end !important; gap: 10px !important; flex-wrap: wrap !important; }
.thanh-cong-cu .chon label span, .chon label span { font-size: 13px !important; color: var(--chu-phu) !important; font-weight: 600 !important; }
.chon input { font-size: 15px !important; font-weight: 600 !important; color: var(--chu) !important; }
.chon .wrap { border-color: var(--vien) !important; border-radius: 10px !important; background: #fff !important; }
.chon .wrap:hover { border-color: var(--cam) !important; }

/* nut */
button { cursor: pointer !important; }
.nut-hieu-ung, .nut-vi-du { background: #fff !important; color: var(--ngoc) !important; border: 1.5px solid #99D5CF !important;
  border-radius: 999px !important; font-size: 14px !important; font-weight: 600 !important; padding: 5px 14px !important;
  min-width: 0 !important; flex: 0 0 auto !important; box-shadow: none !important; }
.nut-hieu-ung:hover, .nut-vi-du:hover { background: #ECFDF8 !important; border-color: var(--ngoc) !important; }
.nut-tao { background: var(--cam) !important; color: #fff !important; border: none !important; border-radius: 12px !important;
  font-size: 17px !important; font-weight: 700 !important; padding: 10px 26px !important; min-width: 0 !important;
  flex: 0 0 auto !important; box-shadow: 0 4px 12px rgba(232,89,12,.28) !important; }
.nut-tao:hover { background: var(--cam-dam) !important; }
.nut-tai-len { background: var(--cam-nhat) !important; color: var(--cam-dam) !important; border: 1.5px solid #FDBA8C !important;
  border-radius: 10px !important; font-weight: 700 !important; font-size: 15px !important; }
.nut-tai-len:hover { background: #FFE8D6 !important; border-color: var(--cam) !important; }

/* o van ban */
.o-van-ban textarea { font-size: 18px !important; line-height: 1.6 !important; color: var(--chu) !important;
  border: 1.5px solid var(--vien) !important; border-radius: 12px !important; padding: 14px 16px !important;
  overflow-y: auto !important; resize: vertical !important; background: #FFFDFB !important; }
.o-van-ban textarea:focus { border-color: var(--cam) !important; box-shadow: 0 0 0 3px rgba(232,89,12,.12) !important; }
.o-van-ban textarea::placeholder { color: #A8A29E !important; }
.hang { align-items: center !important; gap: 8px !important; flex-wrap: wrap !important; }
.hang > .block { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.hang { justify-content: flex-start !important; }
.chu-nho { font-size: 14px; color: var(--chu-phu); font-weight: 600; }
.ghi-chu { font-size: 14px; color: var(--chu-phu); }
.dem { font-size: 15px; color: var(--chu-phu); font-weight: 600; }
.dem.vuot { color: var(--cam-dam); }
.canh-bao { background: var(--cam-nhat); border: 1px solid #FDBA8C; color: var(--cam-dam); border-radius: 10px;
  padding: 8px 12px; font-size: 14px; font-weight: 600; }
.hang-duoi { align-items: center !important; justify-content: space-between !important; flex-wrap: nowrap !important; margin-top: -2px; }
.hang-duoi > div:first-child, .hang-duoi > .html-container { flex: 1 1 auto !important; min-width: 0 !important; }
.hang-duoi > button { margin-left: auto !important; }
.thanh-cong-cu, .thanh-cong-cu > .form, .the > .form, .o-van-ban, .the .block.o-van-ban { border: none !important; background: transparent !important; box-shadow: none !important; padding: 0 !important; }
.dem-wrap .dem { font-size: 16px; }
.dem-wrap .ghi-chu { font-size: 13px; margin-top: 2px; }

/* trinh nghe nhac: cac nut bam duoc co mau */
.ket-qua button, .giong-mau button { color: var(--cam) !important; }
.ket-qua button svg, .giong-mau button svg { color: var(--cam) !important; stroke: currentColor; }
.ket-qua button:hover, .giong-mau button:hover { color: var(--cam-dam) !important; }
.ket-qua .playback, .giong-mau .playback { color: var(--chu) !important; border-color: #9CA3AF !important; font-size: 14px !important; }
.ket-qua [data-testid="waveform-controls"] button, .giong-mau [data-testid="waveform-controls"] button { opacity: 1 !important; }
.ket-qua .icon-button, .giong-mau .icon-button { color: var(--cam) !important; }
.ket-qua .timestamps, .giong-mau .timestamps { color: var(--chu-phu) !important; }
.thong-bao { font-size: 15px; }
.khung-clone { align-items: center !important; gap: 16px !important; background: #FFF8F3 !important;
  border: 1.5px dashed #FDBA8C !important; }
.khung-clone .ghi-chu { font-size: 13px; line-height: 1.5; }
.nho { font-weight: 500; text-transform: none; letter-spacing: 0; }
.clone-trang-thai { display: inline-block; margin-top: 2px; font-size: 14px; font-weight: 600; color: var(--chu-phu); }
.clone-trang-thai.co { color: #047857; }
/* o clone gon: vung tha file 1 dong, nut chon nguon can giua */
.giong-mau button.center, .giong-mau .wrap { min-height: 0 !important; }
.giong-mau .wrap { font-size: 0 !important; padding: 6px 10px !important; flex-direction: row !important; gap: 8px !important;
  justify-content: center !important; align-items: center !important; }
.giong-mau .wrap > * { margin: 0 !important; }
  .giong-mau .wrap .icon-wrap { width: auto !important; height: auto !important; margin: 0 !important; }
.giong-mau .wrap svg { width: 18px !important; height: 18px !important; flex: 0 0 auto; }
.giong-mau .wrap::after { content: "Kéo thả file vào đây, hoặc bấm để chọn file"; font-size: 13px; color: var(--cam-dam); }
.giong-mau .source-selection { display: flex !important; justify-content: center !important; align-items: center !important;
  gap: 10px !important; padding: 6px 0 !important; border-top: 1px solid var(--vien) !important; }
.giong-mau .source-selection button { display: flex !important; align-items: center !important; justify-content: center !important;
  padding: 0 !important; margin: 0 !important; width: 38px !important; height: 38px !important; }
.giong-mau .source-selection button svg { width: 20px !important; height: 20px !important; margin: 0 !important; }
.ls { display: flex; flex-direction: column; gap: 8px; }
.ls-dong { display: flex; align-items: center; gap: 14px; padding: 10px 12px; border: 1px solid var(--vien);
  border-radius: 12px; background: #fff; }
.ls-dong.ls-moi { border-color: #FDBA8C; background: var(--cam-nhat); }
.ls-dong audio { width: 300px; height: 38px; flex: 0 0 auto; }
.ls-dong audio::-webkit-media-controls-panel { background: #FFF1E6; }
.ls-dong audio::-webkit-media-controls-play-button { background-color: var(--cam); border-radius: 50%; }
.ls-chu { flex: 1 1 auto; min-width: 0; }
.ls-mo-ta { font-size: 13px; font-weight: 700; color: var(--ngoc); }
.ls-van-ban { font-size: 14px; color: var(--chu); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ls-tai { flex: 0 0 auto; color: var(--cam-dam) !important; border: 1.5px solid #FDBA8C; background: var(--cam-nhat);
  border-radius: 999px; padding: 4px 12px; font-size: 13px; font-weight: 700; text-decoration: none !important; }
.ls-tai:hover { background: #FFE8D6; }
.ls-trong { color: var(--chu-phu); font-size: 14px; padding: 6px 2px; }
.ls { gap: 8px !important; }
.ls-hang { align-items: center !important; gap: 8px !important; flex-wrap: nowrap !important; }
.ls-hang > .block { flex: 1 1 auto !important; min-width: 0 !important; }
.ls-hang > button { flex: 0 0 auto !important; min-width: 44px !important; width: auto !important; }
.ls-hang .ls-dong { margin: 0 !important; }
.nut-xoa-nho { background: #fff !important; color: #DC2626 !important; border: 1.5px solid #FCA5A5 !important; border-radius: 10px !important;
  font-size: 18px !important; padding: 4px 8px !important; min-width: 0 !important; box-shadow: none !important; }
.nut-xoa-nho:hover { color: #DC2626 !important; border-color: #FCA5A5 !important; background: #FEF2F2 !important; }
.hoi-mot { flex: 0 0 auto !important; gap: 4px !important; flex-wrap: nowrap !important; }
.nut-xoa, .nut-xoa-ok { background: #fff !important; color: #DC2626 !important; border: 1.5px solid #FCA5A5 !important;
  border-radius: 999px !important; font-size: 13px !important; font-weight: 700 !important; padding: 4px 12px !important;
  min-width: 0 !important; box-shadow: none !important; flex: 0 0 auto !important; }
.nut-xoa-ok { background: #DC2626 !important; color: #fff !important; border-color: #DC2626 !important; }
.nut-xoa:hover { background: #FEF2F2 !important; }
.nut-huy { background: #fff !important; color: var(--chu-phu) !important; border: 1.5px solid var(--vien) !important;
  border-radius: 999px !important; font-size: 13px !important; padding: 4px 10px !important; min-width: 0 !important; box-shadow: none !important; flex: 0 0 auto !important; }
.xac-nhan { background: #FEF2F2; border: 1px solid #FCA5A5; border-radius: 10px; padding: 6px 10px !important; }
.hoi-xoa { font-size: 14px; color: #991B1B; }
.phan-trang { justify-content: center !important; align-items: center !important; gap: 10px !important; flex-wrap: nowrap !important; }
.phan-trang > .block { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.trang-so { font-size: 14px; color: var(--chu-phu); font-weight: 600; }
.nut-trang { background: #fff !important; color: var(--cam-dam) !important; border: 1.5px solid #FDBA8C !important;
  border-radius: 999px !important; font-weight: 700 !important; font-size: 14px !important; padding: 4px 14px !important;
  min-width: 0 !important; box-shadow: none !important; flex: 0 0 auto !important; }
.nut-trang:hover:not(:disabled) { background: var(--cam-nhat) !important; }
.nut-trang:disabled { color: #D1D5DB !important; border-color: var(--vien) !important; cursor: default !important; }
#nut-tao.dang-tao, #nut-tao.dang-tao:disabled { background: #E8590C !important; color: #fff !important; opacity: 1 !important; cursor: progress !important; }
.xoay { display: inline-block; width: 15px; height: 15px; border: 2.5px solid rgba(255,255,255,.45); border-top-color: #fff;
  border-radius: 50%; animation: xoay .8s linear infinite; vertical-align: -2px; margin-right: 6px; }
@keyframes xoay { to { transform: rotate(360deg); } }
.chan-trang { text-align: center; font-size: 13px; color: var(--chu-phu); padding: 6px 0 14px; }
.chan-trang a { color: var(--ngoc); font-weight: 600; }
.khung-giong-mau { background: #FFF8F3 !important; border: 1.5px dashed #FDBA8C !important; border-radius: 14px !important;
  padding: 12px 14px !important; gap: 8px !important; }
.khung-giong-mau .ghi-chu { line-height: 1.55; }
.cam { color: var(--cam-dam); }
.giong-mau { border: 1px solid var(--vien) !important; border-radius: 12px !important; background: #fff !important; }
.giong-mau .source-selection button, .giong-mau button[aria-label*="pload"], .giong-mau button[aria-label*="icrophone"],
.giong-mau button[aria-label*="ecord"] { color: var(--cam) !important; }
.giong-mau .source-selection button { border-radius: 10px !important; border: 1.5px solid #FDBA8C !important; background: var(--cam-nhat) !important; }
.giong-mau .upload-container, .giong-mau .wrap { color: var(--cam-dam) !important; }
/* nut nguon: co chu */
.giong-mau .source-selection button { width: auto !important; padding: 0 14px !important; gap: 6px !important; }
.giong-mau .source-selection button:nth-of-type(1)::after { content: "Tải file"; font-size: 14px; font-weight: 700; }
.giong-mau .source-selection button:nth-of-type(2)::after { content: "Ghi âm"; font-size: 14px; font-weight: 700; }
/* tab */
.tabs-chinh { gap: 10px !important; }
.tabs-chinh button[role="tab"] { font-size: 17px !important; font-weight: 700 !important; color: var(--chu-phu) !important;
  padding: 10px 18px !important; }
.tabs-chinh button[role="tab"][aria-selected="true"] { color: var(--cam-dam) !important; border-bottom: 3px solid var(--cam) !important; }
.tabs-chinh button[role="tab"]:hover { color: var(--cam) !important; }
.tabs-chinh > .tab-wrapper, .tabs-chinh .tab-container { border-bottom: 1px solid var(--vien) !important; }
.tabs-chinh .tabitem { padding: 10px 0 0 !important; border: none !important; background: transparent !important; }
.doc-bang { font-size: 14px; color: var(--chu-phu); white-space: nowrap; }
.doc-bang b { color: var(--ngoc); }
.hang-duoi > .block.doc-bang-o { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; margin-right: 12px !important; }
.goi-y-clone { font-size: 14px; color: var(--chu-phu); }
.buoc { font-size: 15px; font-weight: 700; color: var(--chu); margin-top: 4px; }
.buoc span { display: inline-flex; width: 24px; height: 24px; border-radius: 50%; background: var(--cam); color: #fff;
  align-items: center; justify-content: center; font-size: 13px; margin-right: 6px; }
.o-ten input { font-size: 16px !important; border: 1.5px solid var(--vien) !important; border-radius: 10px !important; padding: 10px 12px !important; }
.o-ten input:focus { border-color: var(--cam) !important; }
.o-ten { border: none !important; background: transparent !important; box-shadow: none !important; padding: 0 !important; }
.nut-luu:disabled { background: #F3F4F6 !important; color: #9CA3AF !important; box-shadow: none !important; cursor: not-allowed !important; }
.clone-trang-thai.loi { color: #B91C1C; }
.an-toan { font-size: 13px; color: var(--chu-phu); line-height: 1.6; border-top: 1px dashed #FDBA8C; padding-top: 8px; }
.gl-dong { gap: 16px; }
.gl-ten { flex: 1 1 auto; min-width: 0; font-size: 16px; font-weight: 700; color: var(--chu); }
.gl-dong audio { width: 280px; }
.gl-ten .ls-mo-ta { font-weight: 500; color: var(--chu-phu); margin-top: 2px; }
.nut-dung { background: var(--ngoc) !important; color: #fff !important; border: none !important; border-radius: 999px !important;
  font-size: 13px !important; font-weight: 700 !important; padding: 6px 14px !important; min-width: 0 !important; box-shadow: none !important; flex: 0 0 auto !important; }
.nut-dung:hover { background: #115E59 !important; }
/* icon net manh */
[class^="ic-"]::before, [class*=" ic-"]::before, [class^="lb-"] [data-testid="block-info"]::before, [class*=" lb-"] [data-testid="block-info"]::before {
  content: ""; display: inline-block; width: 1.15em; height: 1.15em; background-color: currentColor; flex: 0 0 auto;
  -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat; -webkit-mask-size: contain; mask-size: contain;
  -webkit-mask-position: center; mask-position: center; vertical-align: -0.2em; margin-right: 6px; }
.nut-xoa-nho.ic-xoa::before { margin-right: 0; width: 18px; height: 18px; }
#nut-tao.dang-tao::before { display: none !important; }
.ic-svg { vertical-align: -0.2em; margin-right: 4px; flex: 0 0 auto; }
.tieu-de-the { display: inline-flex; align-items: center; gap: 6px; }
.tieu-de-the .ic-svg { color: var(--cam); margin-right: 0; }
.ls-tai { display: inline-flex; align-items: center; gap: 4px; }
.ls-tai .ic-svg { margin-right: 0; }
.dau-trang .ten { display: inline-flex; align-items: center; gap: 10px; }
.tabs-chinh button[role="tab"] { display: inline-flex !important; align-items: center !important; }
.tabs-chinh button[role="tab"]:nth-of-type(1)::before, .tabs-chinh button[role="tab"]:nth-of-type(2)::before {
  content: ""; display: inline-block; width: 1.1em; height: 1.1em; background-color: currentColor; margin-right: 6px;
  -webkit-mask: var(--m) no-repeat center / contain; mask: var(--m) no-repeat center / contain; }
.tabs-chinh button[role="tab"]:nth-of-type(1) { --m: var(--ic-song); }
.tabs-chinh button[role="tab"]:nth-of-type(2) { --m: var(--ic-mic); }
.nhan-moi { display: inline-block; background: var(--cam); color: #fff; border-radius: 999px; font-size: 11px;
  padding: 1px 8px; margin-right: 6px; vertical-align: 1px; }
.chon [data-testid="block-info"] { display: inline-flex !important; align-items: center; }
.chon [data-testid="block-info"]::before { color: var(--cam); background-color: var(--cam); }
.hang-chan { align-items: center !important; justify-content: center !important; gap: 12px !important; flex-wrap: wrap !important; }
.hang-chan > .block { flex: 0 0 auto !important; width: auto !important; }
.hang-chan .chan-trang { padding: 6px 0 !important; }
.dau-trang { flex-wrap: nowrap !important; align-items: center !important; }
.dau-trang > button, .dau-trang > .block { align-self: center !important; margin-top: 0 !important; margin-bottom: 0 !important; }
.dau-trang > .block { background: transparent !important; border: none !important; box-shadow: none !important;
  padding: 0 !important; flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.dau-trang > .block.dt-ten { flex: 1 1 auto !important; }
.dau-trang .nhan span { margin-left: 6px; }
.nut-tat { background: rgba(255,255,255,.16) !important; color: #fff !important; border: 1px solid rgba(255,255,255,.55) !important;
  border-radius: 999px !important; font-size: 14px !important; font-weight: 600 !important; padding: 5px 14px !important;
  min-width: 0 !important; box-shadow: none !important; flex: 0 0 auto !important; margin-left: 4px !important; }
.nut-tat:hover { background: #DC2626 !important; border-color: #DC2626 !important; color: #fff !important; }
.da-tat { text-align: center; background: #FFF4EC; border: 1px solid #FDBA8C; color: var(--cam-dam); border-radius: 12px;
  padding: 12px; font-size: 15px; font-weight: 600; }
#tt-bao { position: fixed; top: 0; left: 0; right: 0; z-index: 9999; background: #E8590C; color: #fff; text-align: center;
  font-size: 16px; font-weight: 600; padding: 10px 16px; box-shadow: 0 2px 10px rgba(0,0,0,.2); }
#tt-bao a { color: #fff; text-decoration: underline; }
.hoi-thay { background: #FFF4EC !important; border-color: #FDBA8C !important; }
.hoi-thay-chu { font-size: 14px; color: var(--cam-dam); font-weight: 600; }
"""

TIEU_DE = '<div class="ten">' + svg("mic", 28) + 'Giọng Đọc AI · Tech Dễ Hiểu</div>'
NHAN = '<div class="nhan"><span>Miễn phí</span><span>Chạy offline</span><span>Tiếng Việt</span></div>'

JS_CAI_DAT = """() => {
  if (window.__ttCaiDat) return; window.__ttCaiDat = true;
  // bao mat ket noi / app vua khoi dong lai
  const bao = (html) => {
    let d = document.getElementById('tt-bao');
    if (!html) { if (d) d.remove(); return; }
    if (!d) { d = document.createElement('div'); d.id = 'tt-bao'; document.body.appendChild(d); }
    d.innerHTML = html;
  };
  let maApp = null;
  const kiemTra = async () => {
    try {
      const c = await fetch('/config', {cache: 'no-store'}).then(r => r.json());
      if (maApp === null) maApp = c.app_id;
      if (c.app_id !== maApp) {
        bao('🔄 App vừa được mở lại. Hãy bấm <b>F5</b> (hoặc <a href="javascript:location.reload()">bấm vào đây</a>) để tải lại trang.');
      } else bao(null);
    } catch (e) {
      bao(window.__ttDaTat ? '⏻ App đã tắt. Muốn dùng lại: nhấp đúp biểu tượng <b>Giọng Đọc AI</b> ngoài Desktop.'
        : '⚠️ Mất kết nối với app. Hãy mở lại app bằng biểu tượng <b>Giọng Đọc AI</b> ngoài Desktop, rồi bấm <b>F5</b>.');
    }
  };
  kiemTra(); setInterval(kiemTra, 4000);
  // Viet hoa cac chu tieng Anh trong o ghi am
  const DICH = {"Record": "Bắt đầu ghi", "Stop": "Dừng ghi", "Pause": "Tạm dừng", "Resume": "Tiếp tục",
    "No microphone found": "Không tìm thấy micro", "Select microphone": "Chọn micro",
    "Stop Recording": "Dừng ghi", "Record audio": "Ghi âm", "Upload file": "Tải file"};
  const dichNut = () => {
    document.querySelectorAll('.giong-mau').forEach(g => {
      const w = document.createTreeWalker(g, NodeFilter.SHOW_TEXT);
      let n; while ((n = w.nextNode())) {
        const t = n.nodeValue.trim();
        if (DICH[t]) n.nodeValue = n.nodeValue.replace(t, DICH[t]);
      }
      g.querySelectorAll('option').forEach(o => { if (DICH[o.textContent.trim()]) o.textContent = DICH[o.textContent.trim()]; });
    });
  };
  // chay toi da 1 lan moi khung hinh, tranh vong lap
  let henDich = false;
  const quanSat = new MutationObserver(() => {
    if (henDich) return; henDich = true;
    requestAnimationFrame(() => { henDich = false; quanSat.disconnect(); try { dichNut(); } finally {
      quanSat.observe(document.body, {subtree: true, childList: true}); } });
  });
  quanSat.observe(document.body, {subtree: true, childList: true});
  dichNut();
  // bam nut 'Tai file' -> mo luon cua so chon file
  document.addEventListener('click', (e) => {
    const b = e.target.closest('.giong-mau .source-selection button');
    if (!b) return;
    const ds = [...b.parentElement.querySelectorAll('button')];
    if (ds.indexOf(b) !== 0) return;
    setTimeout(() => { const i = document.querySelector('.giong-mau input[type=file]'); if (i) i.click(); }, 200);
  }, true);
}"""

with gr.Blocks(title="Giọng Đọc AI · Tech Dễ Hiểu") as app:
    gr.HTML(f"<style>{CSS}</style>")
    with gr.Row(elem_classes="dau-trang"):
        gr.HTML(TIEU_DE, elem_classes="dt-ten")
        gr.HTML(NHAN, elem_classes="dt-nhan")
        nut_tat = gr.Button("Tắt app", elem_classes="nut-tat ic-nguon", size="sm", scale=0)
    with gr.Row(visible=False, elem_classes="hang xac-nhan") as hang_tat:
        gr.HTML('<span class="hoi-xoa">Tắt app? Muốn dùng lại thì nhấp đúp biểu tượng <b>Giọng Đọc AI</b> ngoài Desktop.</span>')
        nut_tat_ok = gr.Button("✓ Tắt", elem_classes="nut-xoa-ok", size="sm", scale=0)
        nut_tat_huy = gr.Button("✕ Hủy", elem_classes="nut-huy", size="sm", scale=0)
    o_da_tat = gr.HTML("")

    with gr.Tabs(elem_classes="tabs-chinh") as cac_tab:
        # =============== TAB 1: TAO GIONG ===============
        with gr.Tab("Tạo giọng", id="tao", elem_id="tab-tao"):
            with gr.Column(elem_classes="the"):
                with gr.Row(elem_classes="thanh-cong-cu"):
                    o_giong = gr.Dropdown(ds_lua_chon(), value=MAC_DINH, label="Giọng đọc", elem_classes="chon lb-nguoi", scale=4, min_width=260)
                    o_toc_do = gr.Dropdown(TOC_DO, value="1.0x", label="Tốc độ", elem_classes="chon lb-dong-ho", scale=1, min_width=110)
                    o_dinh_dang = gr.Dropdown(["wav", "mp3"], value="wav", label="Định dạng", elem_classes="chon lb-song", scale=1, min_width=110)
                with gr.Row(elem_classes="hang"):
                    gr.HTML('<span class="goi-y-clone">Muốn đọc bằng giọng của chính bạn?</span>')
                    nut_sang_clone = gr.Button("Thêm giọng của bạn →", elem_classes="nut-vi-du ic-mic", size="sm")

                with gr.Row(elem_classes="hang"):
                    gr.HTML('<span class="chu-nho">VĂN BẢN</span>')
                    nut_cuoi = gr.Button("😄 Cười", elem_classes="nut-hieu-ung", size="sm")
                    nut_tho_dai = gr.Button("😮‍💨 Thở dài", elem_classes="nut-hieu-ung", size="sm")
                    nut_e_hem = gr.Button("🗣️ E hèm", elem_classes="nut-hieu-ung", size="sm")
                o_van_ban = gr.Textbox(
                    show_label=False, lines=9, max_lines=9, autoscroll=False, elem_classes="o-van-ban",
                    placeholder="Dán hoặc gõ văn bản cần đọc vào đây...\n\nMẹo: dấu “…” để ngập ngừng, dấu “!” để đọc mạnh hơn, xuống dòng để nghỉ lâu hơn.",
                )
                with gr.Row(elem_classes="hang-duoi"):
                    o_dem = gr.HTML('<div class="dem-wrap"><div class="dem">0 ký tự · ~0:00</div>'
                                    '<div class="ghi-chu">Không giới hạn ký tự (khuyến nghị 10.000 nếu máy cấu hình yếu)</div></div>')
                    o_doc_bang = gr.HTML(doc_bang(MAC_DINH), elem_classes="doc-bang-o")
                    nut_tao = gr.Button("Tạo giọng", elem_classes="nut-tao ic-mic", elem_id="nut-tao", scale=0)
                o_canh_bao = gr.HTML('<div class="canh-bao">⚠️ Văn bản đã vượt 10.000 ký tự. Nếu máy cấu hình yếu, nên chia nhỏ để tạo nhanh hơn.</div>',
                                     visible=False)
                with gr.Row(elem_classes="hang"):
                    gr.HTML('<span class="chu-nho">Thử nhanh:</span>')
                    nut_vi_du = [gr.Button(ten, elem_classes="nut-vi-du", size="sm") for ten in VI_DU]
                with gr.Row(visible=False, elem_classes="hang xac-nhan hoi-thay") as hang_thay:
                    gr.HTML('<span class="hoi-thay-chu">Ô văn bản đang có nội dung. Thay bằng văn mẫu?</span>')
                    nut_thay_ok = gr.Button("✓ Thay", elem_classes="nut-dung", size="sm", scale=0)
                    nut_thay_huy = gr.Button("✕ Giữ văn bản của tôi", elem_classes="nut-huy", size="sm", scale=0)
                st_mau_cho = gr.State(None)

            with gr.Column(elem_classes="the"):
                with gr.Row(elem_classes="hang-duoi"):
                    gr.HTML('<div class="tieu-de-the">' + svg("tai-nghe", 16) + 'Giọng đã tạo <span class="nho">(mới nhất ở trên)</span></div>')
                    nut_xoa_het = gr.Button("Xóa tất cả", elem_classes="nut-xoa ic-xoa", size="sm", scale=0)
                    nut_mo = gr.Button("Mở thư mục", elem_classes="nut-vi-du ic-thu-muc", size="sm", scale=0)
                with gr.Row(visible=False, elem_classes="hang xac-nhan") as hang_xoa_het:
                    gr.HTML('<span class="hoi-xoa">Xóa <b>tất cả</b> giọng đã tạo? (file được đưa vào Thùng rác, vẫn khôi phục được)</span>')
                    nut_xoa_het_ok = gr.Button("✓ Xóa hết", elem_classes="nut-xoa-ok", size="sm", scale=0)
                    nut_xoa_het_huy = gr.Button("✕ Hủy", elem_classes="nut-huy", size="sm", scale=0)
                o_thong_bao = gr.Markdown(elem_classes="thong-bao")
                o_trong = gr.HTML('<div class="ls-trong">Chưa có giọng nào. Dán văn bản rồi bấm <b>Tạo giọng</b> nhé!</div>')
                st_trang = gr.State(1)
                st_ds = gr.State([])
                o_dong, o_hang, nut_xoa, nut_ok, nut_huy = [], [], [], [], []
                with gr.Column(elem_classes="ls") as khung_ds:
                    for i in range(MOI_TRANG):
                        with gr.Row(visible=False, elem_classes="ls-hang") as hang:
                            o = gr.HTML()
                            x = gr.Button("\u200b", elem_classes="nut-xoa-nho ic-xoa", size="sm", scale=0, min_width=44)
                            ok = gr.Button("✓ Xóa", elem_classes="nut-xoa-ok", size="sm", scale=0, min_width=70, visible=False)
                            huy = gr.Button("✕", elem_classes="nut-huy", size="sm", scale=0, min_width=44, visible=False)
                        o_dong.append(o); o_hang.append(hang); nut_xoa.append(x); nut_ok.append(ok); nut_huy.append(huy)
                with gr.Row(elem_classes="phan-trang"):
                    nut_truoc = gr.Button("‹ Trước", elem_classes="nut-trang", size="sm", scale=0, visible=False)
                    o_trang = gr.HTML("")
                    nut_sau = gr.Button("Sau ›", elem_classes="nut-trang", size="sm", scale=0, visible=False)

        # =============== TAB 2: GIONG CUA TOI ===============
        with gr.Tab("Giọng của tôi", id="cua-toi", elem_id="tab-cua-toi"):
            with gr.Column(elem_classes="the khung-giong-mau"):
                gr.HTML('<div class="tieu-de-the">' + svg("them", 16) + 'Thêm giọng mới</div>')
                gr.HTML('<div class="buoc"><span>1</span>Tải file hoặc ghi âm 3–8 giây <span class="nho" style="background:none;color:var(--chu-phu);width:auto;font-weight:500">'
                        '(nói rõ ràng, chỗ yên tĩnh; nhận .wav, .mp3, .m4a…)</span></div>')
                o_giong_mau = gr.Audio(sources=["upload", "microphone"], type="filepath", show_label=False, elem_classes="giong-mau")
                gr.HTML('<div class="buoc"><span>2</span>Nghe lại, đặt tên rồi lưu</div>')
                with gr.Row(elem_classes="hang-duoi"):
                    o_ten = gr.Textbox(show_label=False, placeholder="Tên giọng, ví dụ: Giọng của tôi", max_lines=1,
                                       elem_classes="o-ten", scale=1)
                    nut_luu = gr.Button("Lưu giọng", elem_classes="nut-tao nut-luu ic-luu", interactive=False, scale=0)
                o_tt_mau = gr.HTML(TT_CHUA)
                gr.HTML('<div class="an-toan">⚠️ Chỉ dùng giọng của bạn hoặc người đã đồng ý.<br>'
                        '🔒 Giọng mẫu chỉ lưu trên máy bạn (thư mục <b>giong_cua_toi</b>), không gửi đi đâu.</div>')

            with gr.Column(elem_classes="the"):
                with gr.Row(elem_classes="hang-duoi"):
                    gr.HTML('<div class="tieu-de-the">' + svg("mic", 16) + 'Giọng đã lưu <span class="nho">(bấm ▶ để nghe lại giọng mẫu)</span></div>')
                    nut_mo_giong = gr.Button("Mở thư mục", elem_classes="nut-vi-du ic-thu-muc", size="sm", scale=0)
                o_tb_giong = gr.Markdown(elem_classes="thong-bao")
                o_trong_g = gr.HTML('<div class="ls-trong">Chưa có giọng nào được lưu. Làm theo bước ① ② ở trên nhé!</div>')
                st_trang_g = gr.State(1)
                st_ds_g = gr.State([])
                g_dong, g_hang, g_dung, g_xoa, g_ok, g_huy = [], [], [], [], [], []
                with gr.Column(elem_classes="ls") as khung_g:
                    for i in range(MOI_TRANG):
                        with gr.Row(visible=False, elem_classes="ls-hang") as hang:
                            o = gr.HTML()
                            d = gr.Button("Dùng giọng này", elem_classes="nut-dung ic-dung", size="sm", scale=0, min_width=130)
                            x = gr.Button("\u200b", elem_classes="nut-xoa-nho ic-xoa", size="sm", scale=0, min_width=44)
                            ok = gr.Button("✓ Xóa", elem_classes="nut-xoa-ok", size="sm", scale=0, min_width=70, visible=False)
                            huy = gr.Button("✕", elem_classes="nut-huy", size="sm", scale=0, min_width=44, visible=False)
                        g_dong.append(o); g_hang.append(hang); g_dung.append(d); g_xoa.append(x); g_ok.append(ok); g_huy.append(huy)
                with gr.Row(elem_classes="phan-trang"):
                    nut_truoc_g = gr.Button("‹ Trước", elem_classes="nut-trang", size="sm", scale=0, visible=False)
                    o_trang_g = gr.HTML("")
                    nut_sau_g = gr.Button("Sau ›", elem_classes="nut-trang", size="sm", scale=0, visible=False)

    gr.HTML('<div class="chan-trang">Sử dụng mô hình mã nguồn mở '
            '<a href="https://github.com/pnnbao97/VieNeu-TTS" target="_blank">VieNeu-TTS</a> · Bộ cài & giao diện: kênh Tech Dễ Hiểu</div>')

    # ---------- lich su (tab 1) ----------
    DAU_RA_TRANG = [st_trang, st_ds] + [x for cap in zip(o_dong, o_hang) for x in cap] + [o_trang, nut_truoc, nut_sau, o_trong, khung_ds]

    def ve_lai(trang, moi=False):
        ra = ve_trang(trang, moi)
        return ra + [gr.update(visible=False)] * (2 * MOI_TRANG) + [gr.update(visible=True)] * MOI_TRANG

    DAU_RA_DAY_DU = DAU_RA_TRANG + nut_ok + nut_huy + nut_xoa

    # ---------- giong da luu (tab 2) ----------
    def ve_giong(trang, giong_hien_tai=None):
        ds = doc_giong_luu()
        so_trang = max(1, (len(ds) + MOI_TRANG - 1) // MOI_TRANG)
        trang = min(max(1, int(trang or 1)), so_trang)
        phan = ds[(trang - 1) * MOI_TRANG: trang * MOI_TRANG]
        ra = [trang, [g["ten"] for g in phan]]
        for i in range(MOI_TRANG):
            if i < len(phan):
                ra += [gr.update(value=the_giong(phan[i])), gr.update(visible=True)]
            else:
                ra += [gr.update(value=""), gr.update(visible=False)]
        ra.append(f'<div class="trang-so">Trang {trang} / {so_trang} · {len(ds)} giọng</div>' if ds else "")
        ra.append(gr.update(interactive=trang > 1, visible=len(ds) > MOI_TRANG))
        ra.append(gr.update(interactive=trang < so_trang, visible=len(ds) > MOI_TRANG))
        ra.append(gr.update(visible=not ds))
        ra.append(gr.update(visible=bool(ds)))
        ra += [gr.update(visible=False)] * (2 * MOI_TRANG) + [gr.update(visible=True)] * (2 * MOI_TRANG)
        # o chon giong: cap nhat danh sach, giu lua chon neu con
        lua_chon = ds_lua_chon()
        if giong_hien_tai is None:
            ra.append(gr.update(choices=lua_chon))
        else:
            ra.append(gr.update(choices=lua_chon, value=giong_hien_tai if giong_hien_tai in lua_chon else MAC_DINH))
        return ra

    DAU_RA_GIONG = ([st_trang_g, st_ds_g] + [x for cap in zip(g_dong, g_hang) for x in cap]
                    + [o_trang_g, nut_truoc_g, nut_sau_g, o_trong_g, khung_g] + g_ok + g_huy + g_xoa + g_dung + [o_giong])

    # ---------- su kien ----------
    o_van_ban.change(dem_ky_tu, o_van_ban, [o_dem, o_canh_bao])
    o_giong.change(doc_bang, o_giong, o_doc_bang, show_progress="hidden")
    nut_cuoi.click(lambda t: (t or "").rstrip() + " [cười] ", o_van_ban, o_van_ban)
    nut_tho_dai.click(lambda t: (t or "").rstrip() + " [thở dài] ", o_van_ban, o_van_ban)
    nut_e_hem.click(lambda t: (t or "").rstrip() + " [hắng giọng] ", o_van_ban, o_van_ban)
    def ap_mau(khoa, giong_hien_tai):
        """Dien van mau + doi giong hop (giu nguyen neu dang dung giong clone)."""
        giong = giong_hien_tai
        if not (giong_hien_tai or "").startswith(TIEN_TO):
            giong = tim_giong_theo_ten(GIONG_THEO_MAU.get(khoa, "")) or giong_hien_tai
        return VI_DU[khoa], gr.update(value=giong), gr.update(visible=False), None

    def bam_mau(khoa, van_ban, giong_hien_tai):
        hien_tai = (van_ban or "").strip()
        if hien_tai and hien_tai not in VI_DU.values():
            return gr.update(), gr.update(), gr.update(visible=True), khoa  # hoi truoc khi thay
        return ap_mau(khoa, giong_hien_tai)

    for nut, khoa in zip(nut_vi_du, VI_DU):
        nut.click(lambda v, g, k=khoa: bam_mau(k, v, g), [o_van_ban, o_giong],
                  [o_van_ban, o_giong, hang_thay, st_mau_cho], show_progress="hidden")
    nut_thay_ok.click(lambda k, g: ap_mau(k, g) if k else (gr.update(), gr.update(), gr.update(visible=False), None),
                      [st_mau_cho, o_giong], [o_van_ban, o_giong, hang_thay, st_mau_cho], show_progress="hidden")
    nut_thay_huy.click(lambda: (gr.update(visible=False), None), None, [hang_thay, st_mau_cho], show_progress="hidden")
    nut_mo.click(lambda: mo_thu_muc(THU_MUC_LUU), None, o_thong_bao, show_progress="hidden")
    nut_mo_giong.click(lambda: mo_thu_muc(THU_MUC_GIONG), None, o_tb_giong, show_progress="hidden")
    nut_sang_clone.click(lambda: gr.Tabs(selected="cua-toi"), None, cac_tab)

    JS_BAT_DAU = """() => {
      const b = document.querySelector('#nut-tao');
      if (!b) return;
      b.dataset.goc = b.dataset.goc || b.innerHTML;
      b.disabled = true; b.classList.add('dang-tao');
      const t0 = Date.now();
      const ve = () => { const s = Math.floor((Date.now() - t0) / 1000);
        b.innerHTML = '<span class="xoay"></span> Đang tạo… ' + Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
      ve(); clearInterval(window.__ttTimer); window.__ttTimer = setInterval(ve, 1000);
    }"""
    JS_XONG = """() => {
      clearInterval(window.__ttTimer);
      const b = document.querySelector('#nut-tao');
      if (b) { b.innerHTML = b.dataset.goc || 'Tạo giọng'; b.disabled = false; b.classList.remove('dang-tao'); }
    }"""
    (nut_tao.click(None, None, None, js=JS_BAT_DAU)
        .then(tao_giong, [o_van_ban, o_giong, o_toc_do, o_dinh_dang], o_thong_bao, show_progress="hidden")
        .then(lambda: ve_lai(1, True), None, DAU_RA_DAY_DU, show_progress="hidden")
        .then(None, None, None, js=JS_XONG))

    nut_truoc.click(lambda t: ve_lai(t - 1), st_trang, DAU_RA_DAY_DU, show_progress="hidden")
    nut_sau.click(lambda t: ve_lai(t + 1), st_trang, DAU_RA_DAY_DU, show_progress="hidden")

    for i in range(MOI_TRANG):
        nut_xoa[i].click(lambda: (gr.update(visible=True), gr.update(visible=True), gr.update(visible=False)), None, [nut_ok[i], nut_huy[i], nut_xoa[i]], show_progress="hidden")
        nut_huy[i].click(lambda: (gr.update(visible=False), gr.update(visible=False), gr.update(visible=True)), None, [nut_ok[i], nut_huy[i], nut_xoa[i]], show_progress="hidden")

        def xoa_mot(trang, ds, i=i):
            if i < len(ds):
                bo_vao_thung_rac(ds[i])
            return ve_lai(trang)
        nut_ok[i].click(xoa_mot, [st_trang, st_ds], DAU_RA_DAY_DU, show_progress="hidden")

    nut_xoa_het.click(lambda: gr.update(visible=True), None, hang_xoa_het, show_progress="hidden")
    nut_xoa_het_huy.click(lambda: gr.update(visible=False), None, hang_xoa_het, show_progress="hidden")

    def xoa_het():
        for ten, _ in doc_tat_ca():
            bo_vao_thung_rac(ten)
        return [gr.update(visible=False)] + ve_lai(1)
    nut_xoa_het_ok.click(xoa_het, None, [hang_xoa_het] + DAU_RA_DAY_DU, show_progress="hidden")

    # tab 2
    o_giong_mau.change(trang_thai_mau, [o_giong_mau, o_ten], [o_tt_mau, nut_luu], show_progress="hidden")
    o_ten.change(trang_thai_mau, [o_giong_mau, o_ten], [o_tt_mau, nut_luu], show_progress="hidden")

    def bam_luu(am_thanh, ten):
        ten = luu_giong(am_thanh, ten)
        return ([None, "", f"✅ Đã lưu giọng **{ten}**. Bấm **Dùng giọng này** để tạo giọng đọc bằng giọng đó.",
                 TT_CHUA, gr.update(interactive=False)] + ve_giong(1))
    nut_luu.click(bam_luu, [o_giong_mau, o_ten], [o_giong_mau, o_ten, o_tb_giong, o_tt_mau, nut_luu] + DAU_RA_GIONG,
                  show_progress="hidden")

    def enter_luu(am_thanh, ten):
        """Nhan Enter o o ten: luu neu du dieu kien, khong thi nhac thieu buoc nao."""
        if not am_thanh:
            return [gr.update(), gr.update(), gr.update(), '<div class="clone-trang-thai loi">⚠️ Chưa có giọng mẫu. Hãy tải file hoặc ghi âm ở bước ① trước.</div>',
                    gr.update()] + [gr.update()] * len(DAU_RA_GIONG)
        if not (ten or "").strip():
            return [gr.update(), gr.update(), gr.update(), '<div class="clone-trang-thai loi">⚠️ Hãy gõ tên cho giọng rồi nhấn Enter.</div>',
                    gr.update()] + [gr.update()] * len(DAU_RA_GIONG)
        return bam_luu(am_thanh, ten)
    o_ten.submit(enter_luu, [o_giong_mau, o_ten], [o_giong_mau, o_ten, o_tb_giong, o_tt_mau, nut_luu] + DAU_RA_GIONG,
                 show_progress="hidden")

    nut_truoc_g.click(lambda t: ve_giong(t - 1), st_trang_g, DAU_RA_GIONG, show_progress="hidden")
    nut_sau_g.click(lambda t: ve_giong(t + 1), st_trang_g, DAU_RA_GIONG, show_progress="hidden")

    for i in range(MOI_TRANG):
        g_xoa[i].click(lambda: (gr.update(visible=True), gr.update(visible=True), gr.update(visible=False), gr.update(visible=False)),
                       None, [g_ok[i], g_huy[i], g_xoa[i], g_dung[i]], show_progress="hidden")
        g_huy[i].click(lambda: (gr.update(visible=False), gr.update(visible=False), gr.update(visible=True), gr.update(visible=True)),
                       None, [g_ok[i], g_huy[i], g_xoa[i], g_dung[i]], show_progress="hidden")

        def xoa_g(trang, ds, hien_tai, i=i):
            if i < len(ds):
                xoa_giong(ds[i])
            return ve_giong(trang, hien_tai)
        g_ok[i].click(xoa_g, [st_trang_g, st_ds_g, o_giong], DAU_RA_GIONG, show_progress="hidden").then(
            lambda: "", None, o_tb_giong, show_progress="hidden")

        def dung_g(ds, i=i):
            if i >= len(ds):
                return gr.update(), gr.update()
            return gr.Tabs(selected="tao"), gr.update(choices=ds_lua_chon(), value=TIEN_TO + ds[i])
        g_dung[i].click(dung_g, st_ds_g, [cac_tab, o_giong], show_progress="hidden")

    def tat_app():
        import threading
        threading.Timer(1.0, lambda: os._exit(0)).start()
        return (gr.update(visible=False),
                '<div class="da-tat">App đã tắt. Bạn có thể đóng tab này.<br>Muốn dùng lại: nhấp đúp biểu tượng <b>Giọng Đọc AI</b> ngoài Desktop.</div>')
    nut_tat.click(lambda: gr.update(visible=True), None, hang_tat, show_progress="hidden")
    nut_tat_huy.click(lambda: gr.update(visible=False), None, hang_tat, show_progress="hidden")
    nut_tat_ok.click(tat_app, None, [hang_tat, o_da_tat], show_progress="hidden").then(
        None, None, None, js="() => { window.__ttDaTat = true; }")

    app.load(lambda: ve_lai(1), None, DAU_RA_DAY_DU, show_progress="hidden")
    app.load(lambda: ve_giong(1), None, DAU_RA_GIONG, show_progress="hidden")
    app.load(None, None, None, js=JS_CAI_DAT)

if __name__ == "__main__":
    print("Giao diện đã sẵn sàng. Trình duyệt sẽ tự mở.")
    app.queue().launch(server_name="127.0.0.1", server_port=int(os.environ.get("GRADIO_SERVER_PORT", "7860")),
                       inbrowser=not os.environ.get("GDAI_KHONG_MO_TRINH_DUYET"), share=False,
                       allowed_paths=[THU_MUC_LUU, THU_MUC_GIONG])

# Khoi dong "Giọng Đọc AI" khong hien cua so den.
# Chay bang pythonw.exe: hien cua so cho nho -> doi app san sang -> mo trinh duyet mac dinh.
# Co loi thi hien hop thong bao kieu Windows.
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(R, "tools", "venv", "Scripts", "python.exe")
NHAT_KY = os.path.join(R, "tools", "nhat_ky.txt")
TEN_APP = "Giọng Đọc AI"
CONG_DAU = 7860
NHAT_KY_MO = os.path.join(R, "tools", "nhat_ky_mo_app.txt")


def ghi(t):
    try:
        with open(NHAT_KY_MO, "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + t + "\n")
    except Exception:
        pass


def hop_thoai(noi_dung, loai="loi"):
    import ctypes
    co = 0x10 if loai == "loi" else 0x40  # MB_ICONERROR / MB_ICONINFORMATION
    ctypes.windll.user32.MessageBoxW(None, noi_dung, TEN_APP, co | 0x00010000)  # MB_SETFOREGROUND


def hoi_app(cong):
    """Hoi qua HTTP xem cong nay co phai app Giong Doc AI khong."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{cong}/config", timeout=2) as r:
            return TEN_APP in json.loads(r.read().decode("utf-8", "ignore")).get("title", "")
    except Exception:
        return False


def la_app_cua_minh(cong):
    """Nhanh: cong con trong (giu cho duoc ngay) thi chac chan khong co app -> khong can hoi HTTP."""
    if cong_trong(cong):
        return False
    return hoi_app(cong)


def cong_trong(cong):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.bind(("127.0.0.1", cong))
            return True
        except OSError:
            return False


def mo_trinh_duyet(url):
    """Mo trinh duyet mac dinh roi dua cua so app len tren cung (Windows hay chan cua so moi)."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    try:
        user32.AllowSetForegroundWindow(-1)  # cho phep trinh duyet tu len truoc
    except Exception:
        pass
    ok = webbrowser.open(url)
    if not ok:
        return False
    het = time.time() + 6
    while time.time() < het:
        thay = []

        @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        def duyet(hwnd, _):
            if user32.IsWindowVisible(hwnd):
                n = user32.GetWindowTextLengthW(hwnd)
                if n:
                    b = ctypes.create_unicode_buffer(n + 1)
                    user32.GetWindowTextW(hwnd, b, n + 1)
                    if TEN_APP in b.value:
                        thay.append(hwnd)
            return True
        user32.EnumWindows(duyet, 0)
        if thay:
            h = thay[0]
            fg = user32.GetForegroundWindow()
            l_fg = user32.GetWindowThreadProcessId(fg, None)
            l_minh = ctypes.windll.kernel32.GetCurrentThreadId()
            gan = l_fg and l_fg != l_minh and user32.AttachThreadInput(l_minh, l_fg, True)
            try:
                user32.keybd_event(0x12, 0, 0, 0)
                user32.keybd_event(0x12, 0, 2, 0)
                if user32.IsIconic(h):
                    user32.ShowWindow(h, 9)
                user32.SetWindowPos(h, -1, 0, 0, 0, 0, 0x0003 | 0x0040)
                user32.SetWindowPos(h, -2, 0, 0, 0, 0, 0x0003 | 0x0040)
                user32.BringWindowToTop(h)
                user32.SetForegroundWindow(h)
            finally:
                if gan:
                    user32.AttachThreadInput(l_minh, l_fg, False)
            ghi("da dua trinh duyet len truoc")
            return True
        time.sleep(0.25)
    ghi("khong tim thay cua so trinh duyet de dua len")
    return True


def moi_truong():
    e = dict(os.environ)
    e.update({
        "UV_PYTHON_INSTALL_DIR": os.path.join(R, "tools", "python"),
        "UV_CACHE_DIR": os.path.join(R, "tools", "cache"),
        "HF_HOME": os.path.join(R, "tools", "models"),
        "HF_HUB_DISABLE_SYMLINKS_WARNING": "1",
        "HF_HUB_DISABLE_TELEMETRY": "1",
        "GRADIO_ANALYTICS_ENABLED": "False",
        "GRADIO_SHARE": "False",
        "PYTHONIOENCODING": "utf-8",
        "PYTHONWARNINGS": "ignore",
        "GDAI_KHONG_MO_TRINH_DUYET": "1",
    })
    return e


def dong_cuoi_nhat_ky(n=6):
    try:
        with open(NHAT_KY, encoding="utf-8", errors="ignore") as f:
            dong = [d.rstrip() for d in f if d.strip()]
        return "\n".join(dong[-n:])
    except Exception:
        return ""


class CuaSoCho:
    """O cho nho kieu Windows 11: net tren man hinh do phan giai cao, bo goc, bong do.
    Neu may khong co tkinter thi bo qua (app van mo binh thuong)."""

    def __init__(self):
        self.tk = None
        try:
            import ctypes
            try:
                ctypes.windll.shcore.SetProcessDpiAwareness(2)  # net o moi ti le 100-200%
            except Exception:
                ctypes.windll.user32.SetProcessDPIAware()
            import tkinter as tk
            from tkinter import font as tkfont
            w = tk.Tk()
            w.withdraw()
            w.title(TEN_APP)
            w.overrideredirect(True)
            w.attributes("-topmost", True)
            f = w.winfo_fpixels("1i") / 96.0  # he so phong to theo DPI
            self.f = f
            ho = set(tkfont.families())
            dam = "Segoe UI Variable Display" if "Segoe UI Variable Display" in ho else "Segoe UI"
            thuong = "Segoe UI Variable Text" if "Segoe UI Variable Text" in ho else "Segoe UI"
            W, H = int(440 * f), int(150 * f)
            w.geometry(f"{W}x{H}+{(w.winfo_screenwidth() - W) // 2}+{(w.winfo_screenheight() - H) // 2}")
            c = tk.Canvas(w, width=W, height=H, bg="#FFFFFF", highlightthickness=0, bd=0)
            c.pack(fill="both", expand=True)
            px = lambda v: int(v * f)

            # icon micro: o vuong bo tron mau cam
            x0, y0, s_ = px(26), px(28), px(52)
            r = px(13)
            cam = "#EA580C"
            for (cx, cy) in [(x0 + r, y0 + r), (x0 + s_ - r, y0 + r), (x0 + r, y0 + s_ - r), (x0 + s_ - r, y0 + s_ - r)]:
                c.create_oval(cx - r, cy - r, cx + r, cy + r, fill=cam, outline=cam)
            c.create_rectangle(x0 + r, y0, x0 + s_ - r, y0 + s_, fill=cam, outline=cam)
            c.create_rectangle(x0, y0 + r, x0 + s_, y0 + s_ - r, fill=cam, outline=cam)
            mx, trang, net = x0 + s_ / 2, "#FFFFFF", max(2, px(3))
            c.create_line(mx, y0 + px(15), mx, y0 + px(26), fill=trang, width=px(10), capstyle="round")
            c.create_arc(mx - px(11), y0 + px(15), mx + px(11), y0 + px(36), start=180, extent=180,
                         style="arc", outline=trang, width=net)
            c.create_line(mx, y0 + px(36), mx, y0 + px(41), fill=trang, width=net, capstyle="round")

            tx = px(96)
            c.create_text(tx, px(30), text=TEN_APP, anchor="nw", font=(dam, 15, "bold"), fill="#111827")
            self.dong1 = c.create_text(tx, px(60), text="Đang khởi động…", anchor="nw", font=(thuong, 11), fill="#374151")
            c.create_text(tx, px(84), text="Lần đầu có thể mất 30–60 giây", anchor="nw", font=(thuong, 9), fill="#9CA3AF")

            # thanh chay manh, bo tron
            self.ray = (px(26), W - px(26), px(122))
            day = max(3, px(4))
            c.create_line(self.ray[0], self.ray[2], self.ray[1], self.ray[2], fill="#FDE7D8", width=day, capstyle="round")
            self.doan = c.create_line(0, self.ray[2], 0, self.ray[2], fill=cam, width=day, capstyle="round")
            self.c, self.t0 = c, time.time()

            w.update_idletasks()
            try:  # bo goc + bong do kieu Windows 11
                hwnd = ctypes.windll.user32.GetParent(w.winfo_id())
                pref = ctypes.c_int(2)  # DWMWCP_ROUND
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(pref), 4)
                GCL_STYLE = -26
                cu = ctypes.windll.user32.GetClassLongPtrW(hwnd, GCL_STYLE)
                ctypes.windll.user32.SetClassLongPtrW(hwnd, GCL_STYLE, cu | 0x00020000)  # CS_DROPSHADOW
            except Exception:
                pass
            w.deiconify()
            self.tk = w
            self._chay_thanh()
        except Exception:
            self.tk = None

    def _chay_thanh(self):
        import math
        a, b, y = self.ray
        dai = (b - a) * 0.28
        t = (time.time() - self.t0) % 1.6 / 1.6
        k = (1 - math.cos(t * math.pi)) / 2  # cham o hai dau, nhanh o giua
        dau = a + (b - a + dai) * k - dai
        self.c.coords(self.doan, max(a, dau), y, min(b, dau + dai), y)
        self.tk.after(16, self._chay_thanh)

    def dat_chu(self, t):
        if self.tk:
            self.tk.after(0, lambda: self.c.itemconfig(self.dong1, text=t))

    def chay(self, cong_viec):
        if not self.tk:
            cong_viec()
            return
        threading.Thread(target=lambda: (cong_viec(), self.tk.after(0, self.tk.destroy)), daemon=True).start()
        self.tk.mainloop()


def main():
    if not os.path.exists(PY):
        hop_thoai("Chưa cài đặt.\n\nHãy nhấp đúp file 1_CAI_DAT.bat trong thư mục app trước nhé.")
        return

    ghi("bat dau")
    cua_so = CuaSoCho()  # hien o cho NGAY, moi viec kiem tra chay phia sau
    ghi("o cho: " + ("co" if cua_so.tk else "khong co tkinter"))
    kq = {"loi": None, "url": None}

    def cong_viec():
        # 1) App dang chay san -> chi mo trinh duyet
        for cong in range(CONG_DAU, CONG_DAU + 10):
            if la_app_cua_minh(cong):
                kq["url"] = f"http://127.0.0.1:{cong}"
                ghi(f"app da chay san o cong {cong}")
                cua_so.dat_chu("App đang chạy, đang mở trình duyệt…")
                time.sleep(0.8)
                return
        # 2) Tim cong trong
        cong = next((c for c in range(CONG_DAU, CONG_DAU + 10) if cong_trong(c)), None)
        if cong is None:
            kq["loi"] = "cong"
            return
        url = f"http://127.0.0.1:{cong}"
        kq["url"] = url
        ghi(f"khoi dong app o cong {cong}")
        e = moi_truong()
        e["GRADIO_SERVER_PORT"] = str(cong)
        os.makedirs(os.path.dirname(NHAT_KY), exist_ok=True)
        f = open(NHAT_KY, "w", encoding="utf-8")
        p = subprocess.Popen([PY, os.path.join(R, "scripts", "giao_dien.py")], cwd=R, env=e,
                             stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                             creationflags=0x08000000 | 0x00000200)  # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
        bat_dau = time.time()
        while True:
            if p.poll() is not None:
                kq["loi"] = "dung"
                return
            if hoi_app(cong):
                ghi("app san sang")
                return
            giay = int(time.time() - bat_dau)
            cua_so.dat_chu(f"Đang khởi động… {giay} giây")
            if giay > 600:
                kq["loi"] = "lau"
                return
            time.sleep(0.5)

    cua_so.chay(cong_viec)

    url = kq["url"] or f"http://127.0.0.1:{CONG_DAU}"
    if kq["loi"] == "cong":
        hop_thoai("Không mở được app vì các cổng 7860–7869 đang bị phần mềm khác chiếm.\n\n"
                  "Hãy khởi động lại máy rồi mở lại app nhé.")
        return
    if kq["loi"] == "dung":
        hop_thoai("App không khởi động được.\n\n" + dong_cuoi_nhat_ky() +
                  f"\n\nChi tiết lỗi nằm trong file:\n{NHAT_KY}\n\n"
                  "Hãy chụp màn hình này và để lại bình luận dưới video nhé!")
        return
    if kq["loi"] == "lau":
        hop_thoai("App khởi động lâu hơn bình thường.\n\n"
                  f"Hãy mở trình duyệt (Chrome, Edge, Cốc Cốc…) và dán địa chỉ này vào:\n\n{url}")
        return
    ok = mo_trinh_duyet(url)
    ghi(f"mo trinh duyet {url}: {ok}, loi={kq['loi']}")
    if not ok:
        hop_thoai(f"App đã sẵn sàng nhưng không tự mở được trình duyệt.\n\n"
                  f"Hãy mở trình duyệt (Chrome, Edge, Cốc Cốc…) và dán địa chỉ này vào:\n\n{url}", "tin")


if __name__ == "__main__":
    try:
        main()
    except Exception as loi:
        hop_thoai(f"Có lỗi khi mở app: {loi}\n\nHãy mở trình duyệt và vào địa chỉ: http://127.0.0.1:{CONG_DAU}")

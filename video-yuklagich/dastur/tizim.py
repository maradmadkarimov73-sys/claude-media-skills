"""Windows bilan ishlash: oyna, papkalar, fayl ochish, uxlatmaslik. (Linux'da faqat sinov uchun yetarli qismi bor.)"""
import ctypes
import logging
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

jurnal = logging.getLogger("dastur.tizim")

NOM = "Video yuklagich"
WINDOWS = os.name == "nt"


def malumot_papkasi() -> Path:
    asos = os.environ.get("LOCALAPPDATA") if WINDOWS else os.environ.get("XDG_DATA_HOME")
    return Path(asos or Path.home() / ("AppData/Local" if WINDOWS else ".local/share")) / "VideoYuklagich"


def _papka(raqam: int) -> Path | None:
    """Windows'ning maxsus papkasi (CSIDL raqami); boshqa diskka yoki OneDrive'ga ko'chirilgan bo'lsa ham topadi."""
    yol = ctypes.create_unicode_buffer(260)
    topildi = ctypes.windll.shell32.SHGetFolderPathW(None, raqam, None, 0, yol) == 0 and yol.value
    return Path(yol.value) if topildi else None


def videolar_papkasi() -> Path:
    asos = _papka(14) if WINDOWS else None
    return (asos or Path.home() / "Videos") / "VideoYuklagich"


# --- oyna
def _brauzer() -> str | None:
    """Alohida oyna ocha oladigan brauzer: Edge (Windows'da doim bor) yoki Chrome."""
    if not WINDOWS:
        return None
    import winreg
    for nom in ("msedge.exe", "chrome.exe"):
        for ildiz in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
            try:
                yol = winreg.QueryValue(ildiz, rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{nom}")
            except OSError:
                continue
            yol = yol.strip('"')
            if os.path.isfile(yol):
                return yol
    return None


def oyna_och(manzil: str):
    if brauzer := _brauzer():
        try:
            subprocess.Popen([brauzer, f"--app={manzil}", "--window-size=1280,840"], close_fds=True)
            return
        except OSError as e:
            jurnal.warning("Brauzer ochilmadi: %s", e)
    if not webbrowser.open(manzil):
        raise RuntimeError("Brauzer topilmadi. Microsoft Edge yoki Google Chrome o'rnating.")


def xato_oynasi(matn: str):
    if WINDOWS:
        ctypes.windll.user32.MessageBoxW(None, matn, NOM, 0x10 | 0x10000)       # xato belgisi, oldinga chiqadi
    else:
        print(matn, file=sys.stderr)


# --- fayl va papkalar
def faylni_och(yol: str):
    if WINDOWS:
        os.startfile(yol)
    else:
        subprocess.Popen(["xdg-open", yol])


havolani_och = faylni_och


def papkada_korsat(yol: str):
    if WINDOWS:
        subprocess.Popen(f'explorer.exe /select,"{os.path.normpath(yol)}"')
    else:
        faylni_och(os.path.dirname(yol))


def papka_tanla(boshlangich: str) -> str | None:
    """Windows'ning papka tanlash oynasi. Bekor qilinsa None."""
    if not WINDOWS:
        return None
    from ctypes import wintypes as w
    shell, ole, user = ctypes.WinDLL("shell32"), ctypes.WinDLL("ole32"), ctypes.WinDLL("user32")
    Javobchi = ctypes.WINFUNCTYPE(ctypes.c_int, w.HWND, w.UINT, w.LPARAM, w.LPARAM)

    class Sozlama(ctypes.Structure):
        _fields_ = [("egasi", w.HWND), ("ildiz", ctypes.c_void_p), ("nom", ctypes.c_void_p), ("sarlavha", w.LPCWSTR),
                    ("bayroq", w.UINT), ("javobchi", Javobchi), ("lparam", w.LPARAM), ("rasm", ctypes.c_int)]

    user.SendMessageW.argtypes = [w.HWND, w.UINT, ctypes.c_size_t, ctypes.c_wchar_p]
    user.SetWindowPos.argtypes = [w.HWND, w.HWND, *[ctypes.c_int] * 4, w.UINT]
    shell.SHBrowseForFolderW.argtypes, shell.SHBrowseForFolderW.restype = [ctypes.POINTER(Sozlama)], ctypes.c_void_p
    shell.SHGetPathFromIDListW.argtypes = [ctypes.c_void_p, w.LPWSTR]
    ole.CoTaskMemFree.argtypes = [ctypes.c_void_p]

    @Javobchi
    def javobchi(oyna, xabar, *_):
        if xabar == 1:                                                          # BFFM_INITIALIZED
            user.SendMessageW(oyna, 0x400 + 103, 1, boshlangich)                # BFFM_SETSELECTIONW
            user.SetWindowPos(oyna, w.HWND(-1), 0, 0, 0, 0, 0x1 | 0x2)          # brauzer ortida qolib ketmasin
            user.SetForegroundWindow(oyna)
        return 0

    ole.OleInitialize(None)
    try:
        # BIF_RETURNONLYFSDIRS | BIF_EDITBOX | BIF_NEWDIALOGSTYLE
        s = Sozlama(None, None, None, "Videolar qaysi papkaga yuklansin?", 0x1 | 0x10 | 0x40, javobchi, 0, 0)
        royxat = shell.SHBrowseForFolderW(ctypes.byref(s))
        if not royxat:
            return None
        yol = ctypes.create_unicode_buffer(32768)
        topildi = shell.SHGetPathFromIDListW(royxat, yol)
        ole.CoTaskMemFree(royxat)
        return yol.value if topildi else None
    finally:
        ole.OleUninitialize()


def yorliq_yasa():
    """Ish stoliga dastur yorlig'ini qo'yadi (Windows'ning IShellLink xizmati orqali)."""
    if not WINDOWS:
        return
    import uuid
    from ctypes import wintypes as w
    ole = ctypes.WinDLL("ole32")
    ole.CoCreateInstance.argtypes = [ctypes.c_char_p, ctypes.c_void_p, w.DWORD, ctypes.c_char_p,
                                     ctypes.POINTER(ctypes.c_void_p)]
    ole.CoCreateInstance.restype = ctypes.HRESULT

    def kimlik(boshi):
        return uuid.UUID(f"{boshi}-0000-0000-c000-000000000046").bytes_le

    def usul(raqam, *turlar):
        return ctypes.WINFUNCTYPE(ctypes.HRESULT, *turlar)(raqam, "yorliq")

    dastur = Path(__file__).parent
    ole.OleInitialize(None)
    yorliq, fayl = ctypes.c_void_p(), ctypes.c_void_p()
    ozod = ctypes.WINFUNCTYPE(ctypes.c_ulong)(2, "Release")
    try:
        ole.CoCreateInstance(kimlik("00021401"), None, 1, kimlik("000214f9"), ctypes.byref(yorliq))
        usul(20, w.LPCWSTR)(yorliq, str(Path(sys.executable).with_name("pythonw.exe")))         # SetPath
        usul(11, w.LPCWSTR)(yorliq, "-m dastur")                                                # SetArguments
        usul(9, w.LPCWSTR)(yorliq, str(dastur.parent))                                          # SetWorkingDirectory
        usul(17, w.LPCWSTR, ctypes.c_int)(yorliq, str(dastur / "belgi.ico"), 0)                 # SetIconLocation
        usul(0, ctypes.c_char_p, ctypes.POINTER(ctypes.c_void_p))(yorliq, kimlik("0000010b"), ctypes.byref(fayl))
        usul(6, w.LPCWSTR, w.BOOL)(fayl, str(_papka(0x10) / f"{NOM}.lnk"), True)                # IPersistFile::Save
    finally:
        for x in (fayl, yorliq):
            if x:
                ozod(x)
        ole.OleUninitialize()


def uxlatma(band: bool):
    """Yuklash paytida kompyuter o'zi uxlab qolmasin (ekran o'chishi mumkin). Doim bitta ipdan chaqiriladi."""
    if WINDOWS:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | (0x1 if band else 0))

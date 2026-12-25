"""AES-IGE shifrini Python bilan birga keladigan OpenSSL (libcrypto) orqali tez bajarish.

Telethon Windows'da tizim kutubxonasini topa olmaydi va sof Python'ga o'tadi, u esa sekundiga
0.5 MB atrofida. Bu yerdagi variant o'nlab MB/s beradi va qo'shimcha dastur talab qilmaydi.
"""
import ctypes
import ctypes.util
import os
import sys


class _Kalit(ctypes.Structure):
    _fields_ = [("rd_key", ctypes.c_uint32 * 60), ("rounds", ctypes.c_int)]


def _och():
    if sys.platform == "win32":
        import _hashlib  # shu modul yonida libcrypto-3.dll turadi
        lib = ctypes.CDLL(os.path.join(os.path.dirname(_hashlib.__file__), "libcrypto-3.dll"))
    else:
        lib = ctypes.CDLL(ctypes.util.find_library("crypto") or "libcrypto.so.3")
    lib.AES_ige_encrypt.argtypes = [ctypes.c_char_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(_Kalit),
                                    ctypes.c_void_p, ctypes.c_int]
    lib.AES_ige_encrypt.restype = None
    for f in (lib.AES_set_encrypt_key, lib.AES_set_decrypt_key):
        f.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(_Kalit)]
    return lib


try:
    _lib = _och()
except (OSError, AttributeError, ImportError):
    _lib = None


def _ige(matn, kalit, iv, shifrlash):
    jadval = _Kalit()
    tayyorla = _lib.AES_set_encrypt_key if shifrlash else _lib.AES_set_decrypt_key
    if tayyorla(bytes(kalit), len(kalit) * 8, ctypes.byref(jadval)):
        raise ValueError("AES kaliti yaroqsiz")
    if len(matn) % 16 or len(iv) != 32:
        raise ValueError("AES bloki yaroqsiz")
    natija = ctypes.create_string_buffer(len(matn))
    iv = ctypes.create_string_buffer(bytes(iv), 32)
    _lib.AES_ige_encrypt(bytes(matn), natija, len(matn), ctypes.byref(jadval), iv, int(shifrlash))
    return natija.raw


def shifrla(ochiq, kalit, iv):
    return _ige(ochiq, kalit, iv, True)


def och(shifrlangan, kalit, iv):
    return _ige(shifrlangan, kalit, iv, False)


def ulash() -> bool:
    """Telethon'ni shu tez variantga o'tkazadi. Kutubxona topilmasa False (sekin, lekin ishlaydi)."""
    if _lib is None:
        return False
    from telethon.crypto import libssl
    libssl.encrypt_ige, libssl.decrypt_ige = shifrla, och
    return True

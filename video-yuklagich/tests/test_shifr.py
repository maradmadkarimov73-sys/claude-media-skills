"""AES-IGE: tizimdagi libcrypto orqali tez, natijasi sof Python variant bilan bir xil."""
import os
import time

from telethon.crypto import aes, libssl

from dastur import shifr


def test_tez_shifr_telethonning_sof_python_varianti_bilan_bir_xil(monkeypatch):
    kalit, iv, ochiq = os.urandom(32), os.urandom(32), os.urandom(4096)
    monkeypatch.setattr(libssl, "encrypt_ige", None)
    monkeypatch.setattr(libssl, "decrypt_ige", None)
    sekin = aes.AES.encrypt_ige(ochiq, kalit, iv)
    assert shifr.shifrla(ochiq, kalit, iv) == sekin
    assert shifr.och(sekin, kalit, iv) == ochiq == aes.AES.decrypt_ige(sekin, kalit, iv)


def test_ulash_telethonni_tez_shifrga_otkazadi(monkeypatch):
    monkeypatch.setattr(libssl, "encrypt_ige", None)
    monkeypatch.setattr(libssl, "decrypt_ige", None)
    assert shifr.ulash()
    kalit, iv, ochiq = os.urandom(32), os.urandom(32), os.urandom(512 * 1024)
    boshi = time.perf_counter()
    for _ in range(4):
        assert aes.AES.decrypt_ige(aes.AES.encrypt_ige(ochiq, kalit, iv), kalit, iv) == ochiq
    assert time.perf_counter() - boshi < 1      # sof Python'da shu ish 10 soniyadan oshadi

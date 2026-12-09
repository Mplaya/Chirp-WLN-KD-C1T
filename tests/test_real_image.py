"""Checks the driver against an image downloaded from a real KD-C1T."""
import sys, os, importlib.util, builtins
CHIRP = sys.argv[1]; sys.path.insert(0, CHIRP)
builtins._ = getattr(builtins, "_", lambda s: s)
here = os.path.dirname(os.path.abspath(__file__))
from chirp import directory as _dir
_dir.enable_reregistrations()  # same as CHIRP's File -> Load Module
spec = importlib.util.spec_from_file_location("wln_kdc1t", os.path.join(here, "..", "wln_kdc1t.py"))
drv = importlib.util.module_from_spec(spec); spec.loader.exec_module(drv)

r = drv.KDC1TRadio(os.path.join(here, "images", "WLN_KD-C1T.img"))
before = r.get_mmap().get_packed()

# channels as shown by the vendor KDC1_TU software
expect = [(446093750, "DTCS", 466), (446018750, "DTCS", 343), (446031250, "TSQL", 107.2),
          (446043750, "TSQL", 110.9), (446056250, "TSQL", 229.1), (446068750, "TSQL", 254.1),
          (446081250, "TSQL", 100.0), (446093750, "TSQL", 114.8), (446006250, "", None),
          (446018750, "TSQL", 88.5), (446031250, "TSQL", 88.5), (446068750, "DTCS", 165),
          (446043750, "DTCS", 123), (446018750, "DTCS", 155), (446056250, "DTCS", 134),
          (446068750, "TSQL", 69.3)]
for n, (f, tm, t) in enumerate(expect, 1):
    m = r.get_memory(n)
    assert m.freq == f and m.tmode == tm and m.mode == "NFM" and str(m.power).startswith("High"), (n, m)
    if tm == "TSQL": assert m.ctone == t, (n, m.ctone)
    if tm == "DTCS": assert m.dtcs == t and m.dtcs_polarity == "NN", (n, m.dtcs)
print("16 channels match the vendor software")

st = r.get_settings()
basic = [g for g in st if g.get_name() == "basic"][0]
vals = {e.get_name(): str(e.value) for e in basic}
print("settings:", vals)
assert vals["voice"] == "Turkish" and vals["squelch"] == "4" and vals["tot"] == "60 seconds"

r.set_settings(st)                       # unchanged round trip
assert r.get_mmap().get_packed() == before, "round trip changed the image"
print("settings round trip leaves image unchanged")

basic._elements["voice"].value = "English"
r.set_settings(st)
after = r.get_mmap().get_packed()
assert after[0x12F] == 0xFE, hex(after[0x12F])
assert after[:0x12F] == before[:0x12F] and after[0x130:] == before[0x130:]
print("voice -> English writes 0x%02X (upper bits kept), nothing else changed" % after[0x12F])

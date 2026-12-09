import sys, os, threading, time, logging, importlib.util, shutil
CHIRP = sys.argv[1]; sys.path.insert(0, CHIRP)
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import serial
import builtins; builtins._ = getattr(builtins, "_", lambda s: s)  # CHIRP gettext
from chirp import directory, chirp_common, errors
import fake_kdc1t
from chirp import directory as _dir
_dir.enable_reregistrations()  # same as CHIRP's File -> Load Module
spec = importlib.util.spec_from_file_location("wln_kdc1t", os.path.join(here, "..", "wln_kdc1t.py"))
drv = importlib.util.module_from_spec(spec); spec.loader.exec_module(drv)

src = os.path.join(CHIRP, "tests/images/Retevis_RT622.img")
memfile = "/tmp/kdc1t_mem.bin"; shutil.copy(src, memfile)
orig = open(memfile, "rb").read()[:0x400]
ready = {}
threading.Thread(target=fake_kdc1t.run, args=(memfile, lambda n: ready.setdefault("p", n), 300), daemon=True).start()
while "p" not in ready: time.sleep(0.05)
port = ready["p"]

def pipe(): return serial.Serial(port, 9600, timeout=0.6)

# 1) stock KD-C1 driver must fail (that's what the user saw)
from chirp.drivers import retevis_rt22
try:
    r = retevis_rt22.KDC1(pipe()); r.status_fn = lambda s: None; r.sync_in()
    print("STOCK KD-C1: unexpectedly worked")
except errors.RadioError as e:
    print("STOCK KD-C1 fails as expected:", type(e).__name__, e)
time.sleep(1)

# 2) new driver download
r = drv.KDC1TRadio(pipe()); r.status_fn = lambda s: None
t = time.time(); r.sync_in(); print("download ok in %.1fs" % (time.time()-t))
assert r.get_mmap().get_packed() == orig, "download mismatch"
print("download matches radio memory")
m = r.get_memory(1); print("ch1:", m.freq, m.mode, m.power, m.tmode)

# 3) edit + upload
m.freq = 446093750; r.set_memory(m)
r._memobj.settings.squelch = 7
r.pipe = pipe(); t = time.time(); r.sync_out(); print("upload ok in %.1fs" % (time.time()-t))
time.sleep(0.5)
out = open(memfile + ".out", "rb").read()
exp = bytearray(orig)
for s_, e_, _ in r._ranges: exp[s_:e_] = r.get_mmap().get_packed()[s_:e_]
assert out == bytes(exp), "upload mismatch"
assert out[0x134] == 7
print("upload verified: radio memory now matches edited image (squelch=%d)" % out[0x134])
print("features bands:", r.get_features().valid_bands)

# 4) password: put "1A2B3C" into the fake radio, read it, clear it
mem = bytearray(open(memfile + ".out", "rb").read())
mem[0x360:0x366] = bytes([1, 10, 2, 11, 3, 12])
open(memfile + ".pw", "wb").write(bytes(mem))
ready2 = {}
threading.Thread(target=fake_kdc1t.run, args=(memfile + ".pw", lambda n: ready2.setdefault("p", n), 300), daemon=True).start()
while "p" not in ready2: time.sleep(0.05)
r = drv.KDC1TRadio(serial.Serial(ready2["p"], 9600, timeout=0.6)); r.status_fn = lambda s: None
r.sync_in()
st = r.get_settings()
grp = [g for g in st if g.get_name() == "password"][0]
print("password shown in CHIRP:", str(grp["pw_current"].value))
assert str(grp["pw_current"].value) == "1A2B3C"
grp["pw_clear"].value = True
r.set_settings(st)          # whole settings tree round-trips through the parent too
r.pipe = serial.Serial(ready2["p"], 9600, timeout=0.6); r.sync_out(); time.sleep(0.5)
out = open(memfile + ".pw.out", "rb").read()
assert out[0x360:0x366] == b"\xff" * 6 and out[0x366:0x370] == bytes(mem[0x366:0x370])
assert out[:0x360] == bytes(mem[:0x360])
print("password removed in radio memory; nothing else changed")

# 5) ham variant: 433.500 is accepted and stored as BCD; 450 MHz is rejected
h = drv.KDC1THamRadio(None); h._mmap = r._mmap; h.process_mmap()
m = h.get_memory(2); m.freq = 433500000; m.duplex = ""; m.power = h.get_features().valid_power_levels[0]
print("ham validate 433.5:", h.validate_memory(m) or "OK")
h.set_memory(m); print("ch2 now:", h.get_memory(2).freq)
m.freq = 450000000; print("ham validate 450.0:", [str(x) for x in h.validate_memory(m)])
print("PMR model validate 433.5:", [str(x) for x in r.validate_memory(h.get_memory(2))])

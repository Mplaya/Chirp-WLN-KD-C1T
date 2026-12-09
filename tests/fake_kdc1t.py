"""Emulates a WLN KD-C1T on a pseudo-terminal, following the protocol of
the vendor KDC1_TU 1.05 software. Used to test the CHIRP driver."""
import os, pty, select, sys, time, tty

def run(memfile, ready_cb=None, lifetime=120):
    mem = bytearray(open(memfile, "rb").read()[:0x400])
    m, s = pty.openpty(); tty.setraw(m); tty.setraw(s)
    name = os.ttyname(s)
    if ready_cb: ready_cb(name)
    buf = b""; prog = False; end = time.time() + lifetime
    writes = []
    def rd():
        r, _, _ = select.select([m], [], [], 0.05)
        return os.read(m, 256) if r else b""
    while time.time() < end:
        buf += rd()
        if not prog:
            if b"TUOGRGS" in buf:
                os.write(m, b"\x06"); buf = buf.split(b"TUOGRGS", 1)[1]; prog = True
            buf = buf[-16:]
            continue
        if not buf: continue
        c = buf[:1]
        if c == b"\x02":
            os.write(m, b"\x00\x00\x00\x00\x00\x00\xf8\x75"); buf = buf[1:]  # ident of a real KD-C1T
        elif c == b"\x06":
            os.write(m, b"\x06"); buf = buf[1:]
        elif c == b"E":
            prog = False; buf = buf[1:]
        elif c == b"R":
            if len(buf) < 4: continue
            a = (buf[1] << 8) | buf[2]; n = buf[3]
            os.write(m, b"W" + buf[1:4] + bytes(mem[a:a+n])); buf = buf[4:]
        elif c == b"W":
            if len(buf) < 4: continue
            n = buf[3]
            if len(buf) < 4 + n: continue
            a = (buf[1] << 8) | buf[2]
            mem[a:a+n] = buf[4:4+n]; writes.append(a)
            os.write(m, b"\x06"); buf = buf[4+n:]
            open(memfile + ".out", "wb").write(bytes(mem))
        else:
            buf = buf[1:]   # e.g. 0x07: the real radio does not answer it

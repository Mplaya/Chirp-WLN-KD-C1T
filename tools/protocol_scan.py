#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
telsiz_tarama.py - Bilinmeyen bir telsizin hangi programlama protokolune
cevap verdigini bulmak icin tarama araci.

Ne yapar:
  CHIRP projesinin tum surucularinden cikarilmis ~125 "programlama moduna gir"
  komutunu, farkli seri port hizlarinda tek tek telsize gonderir ve telsiz
  HERHANGI bir bayt geri gonderirse bunu kaydeder.

Ne yapmaz:
  Telsize hicbir ayar/hafiza YAZMAZ. Sadece giris komutu gonderir, cevap
  gelirse "E" (cikis) gonderir. Telsizin ayarlari degismez.

Kullanim:
  pip install pyserial
  python telsiz_tarama.py                 -> portlari listeler
  python telsiz_tarama.py COM1            (Windows)
  python telsiz_tarama.py /dev/cu.usbserial-120   (macOS)
  Secenekler:
    --hizli      sadece 9600 baud dener (~3 dk)
    --otomatik   cevap gelince beklemeden devam eder

Sonuc: Ayni klasore telsiz_tarama_log.txt yazilir.

Yazar / Author: Melih, TA2BCE - https://mdev.tr
"""
import sys
import time
import datetime

try:
    import serial
    import serial.tools.list_ports
except ImportError:
    print("pyserial yuklu degil. Once su komutu calistirin:\n  pip install pyserial")
    sys.exit(1)

MAGICS = [
    ('50524f47524753', 'retevis_rt22'),
    ('0250524f4752414d', 'bf_t8'),
    ('0550524f4752414d', 'bf_t1'),
    ('4337373748414d', 'retevis_h777v4'),
    ('4c524f4752414d', 'h777'),
    ('50524f4752414d', 'ft4,h777,radtel_t18,retevis_ra86,retevis_ra87,tk270,tk760'),
    ('50524f4852414d', 'retevis_rt21'),
    ('50524f4955414d', 'retevis_rt23'),
    ('50575047393730', 'h777'),
    ('5432313047414d', 'retevis_h777v4'),
    ('504741353838', 'retevis_rb17p'),
    ('50474d32303137', 'retevis_rt87'),
    ('50484f47520130', 'retevis_rt21'),
    ('50484f475208b2', 'retevis_rt21'),
    ('50484f475209b2', 'retevis_rt21'),
    ('50484f47520b28', 'retevis_rb28'),
    ('50484f475214d4', 'retevis_rt21'),
    ('50484f4752280b', 'retevis_rb28'),
    ('50484f47523683', 'retevis_rt21'),
    ('50484f4752485c', 'retevis_rt21'),
    ('50484f4752515e', 'retevis_rt21'),
    ('50484f47525170', 'retevis_rb28'),
    ('50484f4752535d', 'retevis_rt21'),
    ('50484f47525b17', 'retevis_rb28'),
    ('50484f4752a7b8', 'retevis_rt21'),
    ('50484f4752cd91', 'retevis_rt21'),
    ('50484f4752f59a', 'retevis_rt21'),
    ('50524d5a554e45', 'retevis_rt21'),
    ('50524f41385553', 'retevis_rt21'),
    ('50524f4752414c', 'radtel_t18'),
    ('50524f4752414d4254313155', 'radtel_rt900'),
    ('50524f4752414d4254383055', 'radtel_rt900'),
    ('50524f4752414d4a43333755', 'mml_jc8810'),
    ('50524f4752414d4a43383155', 'mml_jc8810'),
    ('50524f4752414d61', 'th_uv8000'),
    ('50524f4752414d62', 'th_uv8000'),
    ('50524f47524f4d42464855', 'ga510'),
    ('50524f47524f4d43443255', 'retevis_rt76p'),
    ('50524f47524f4d4a4a434355', 'radtel_rt490'),
    ('50524f47524f4d53485855', 'ga510'),
    ('50524f47524f4d574c5455', 'ga510'),
    ('50524f4d5f4c494e', 'lt725uv'),
    ('50524f4752414d42464e4f524d414c55', 'baofeng_uv17pro'),
    ('50524f4752414d434f4c4f5250524f55', 'baofeng_uv17pro'),
    ('50524f4752414d424635525445434855', 'baofeng_uv17pro'),
    ('50524f4752414d4246474d5253303555', 'baofeng_uv17pro'),
    ('50524f4752414d42462d4b3650524f55', 'baofeng_uv17pro'),
    ('50524f4752414d474d525335524d4955', 'baofeng_uv17pro'),
    ('50524f47523646', 'radtel_rt620'),
    ('50524f47333333', 'thuv1f'),
    ('50524f4752413a', 'th9000'),
    ('50524f4752414d02', 'puxing'),
    ('50524f475556365802', 'wouxun'),
    ('50bbff0125984d', 'uv5r'),
    ('50bbff20120725', 'uv5r'),
    ('50bbff13a111dd', 'uv5r'),
    ('50bbff20130105', 'uv5r(uv82)'),
    ('50bbff20120823', 'uv5r(uv6)'),
    ('50bbff1203984d', 'uv5r(uv6 orig)'),
    ('50bbff20140413', 'uv5r(a58)'),
    ('50bbff20120625', 'uv5r(uv5g)'),
    ('0250524f475241', 'fd268'),
    ('0250594e4352414d', 'br3'),
    ('2022', 'baofeng_digital'),
    ('31524f4752414d', 'radtel_t18'),
    ('3231051078', 'retevis_rb15'),
    ('34374f4752414d', 'radtel_t18'),
    ('345205109b', 'radtel_rt880g'),
    ('3538051082', 'iradio_uv_5118plus'),
    ('37304f4752414d', 'radtel_t18'),
    ('38334f4752414d', 'radtel_t18'),
    ('38414f4752414d', 'radtel_t18'),
    ('3933051081', 'iradio_uv_5118'),
    ('39434f4752414d', 'radtel_t18'),
    ('41354f4752414d', 'radtel_t18'),
    ('43373031524144', 'radtel_t18'),
    ('43384f4752414e', 'radtel_t18'),
    ('4831394752414d', 'radtel_t18'),
    ('48524b2d3238323048', 'd9000'),
    ('4a534f47524150', 'retevis_rt18'),
    ('4b414f4752414d', 'radtel_t18'),
    ('4b564f4752414d', 'radtel_t18'),
    ('4d43502d3541', 'thk20'),
    ('4d5443383843554d4853334537424e2d', 'th_uv8000'),
    ('5331394752414d', 'radtel_t18'),
    ('5354442d4d31312d', 'tdm11'),
    ('5354442d4d3131ff', 'tdm11'),
    ('5354442d4d3132ff', 'tdm11'),
    ('54594f4752414d', 'radioddity_r2'),
    ('5520150916454d02', 'btech'),
    ('5520150920454d02', 'btech'),
    ('5520150925014d02', 'btech'),
    ('5520151212014d02', 'btech'),
    ('5520160801ffdc02', 'btech'),
    ('5520161118ffdc02', 'btech'),
    ('5520161228ffdc02', 'btech'),
    ('5520170703ffdc02', 'btech'),
    ('5520181018ffdc02', 'btech'),
    ('5520181102ffdc02', 'btech'),
    ('5520210123ffdc02', 'btech'),
    ('5520210327ffdc02', 'btech'),
    ('55a5b54555454d02', 'btech'),
    ('5636364c494e4b', 'vgc'),
    ('8082', 'baofeng_digital'),
    ('fefeeeefe055563239fd', 'th_uv88'),
    ('fefeeeefe055563738fd', 'th_uv88'),
    ('fefeeeefe055563838fd', 'th_uv88'),
    ('fefeeeefe055563938fd', 'th_uv88'),
    ('fefeeeefe055563939fd', 'th_uv88'),
    ('fefeeeefe255563239fd', 'th_uv88'),
    ('fefeeeefe255563738fd', 'th_uv88'),
    ('fefeeeefe255563838fd', 'th_uv88'),
    ('fefeeeefe255563938fd', 'th_uv88'),
    ('fefeeeefe255563939fd', 'th_uv88'),
    ('fefeeeefe355563239fd', 'th_uv88'),
    ('fefeeeefe355563738fd', 'th_uv88'),
    ('fefeeeefe355563838fd', 'th_uv88'),
    ('fefeeeefe355563938fd', 'th_uv88'),
    ('fefeeeefe355563939fd', 'th_uv88'),
    ('fefeeeefe555563239fd', 'th_uv88'),
    ('fefeeeefe555563738fd', 'th_uv88'),
    ('fefeeeefe555563838fd', 'th_uv88'),
    ('fefeeeefe555563938fd', 'th_uv88'),
    ('fefeeeefe555563939fd', 'th_uv88'),
    ('ffffffff0c50524f47523646', 'radtel_rt620'),
]

BAUD_MAIN = 9600
BAUD_OTHER = [19200, 38400, 115200, 57600, 4800, 2400]
READ_WINDOW = 0.45   # cevap icin bekleme (sn)
GAP = 0.15           # denemeler arasi bekleme (sn)

LOG_NAME = "telsiz_tarama_log.txt"
log_f = None


def log(msg, also_print=True):
    line = "%s  %s" % (datetime.datetime.now().strftime("%H:%M:%S"), msg)
    if also_print:
        print(msg)
    log_f.write(line + "\n")
    log_f.flush()


def hx(b):
    return " ".join("%02X" % x for x in b) if b else "(bos)"


def printable(b):
    return "".join(chr(x) if 32 <= x < 127 else "." for x in b)


def list_ports():
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        print("Hic seri port bulunamadi. Kablo takili mi?")
    else:
        print("Bulunan portlar:")
        for p in ports:
            print("  %-28s %s" % (p.device, p.description))
    print("\nKullanim: python telsiz_tarama.py <PORT>   (orn: COM1 veya /dev/cu.usbserial-120)")


def read_for(ser, seconds):
    end = time.time() + seconds
    buf = b""
    while time.time() < end:
        n = ser.in_waiting
        if n:
            buf += ser.read(n)
            end = max(end, time.time() + 0.1)  # gelen veri varsa biraz daha bekle
        else:
            time.sleep(0.01)
    return buf


def attempt(ser, magic, bytewise):
    ser.reset_input_buffer()
    if bytewise:
        for i in range(len(magic)):
            ser.write(magic[i:i + 1])
            time.sleep(0.01)
    else:
        ser.write(magic)
    ser.flush()
    return read_for(ser, READ_WINDOW)


def main():
    global log_f
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    quick = "--hizli" in sys.argv
    auto = "--otomatik" in sys.argv
    if not args:
        list_ports()
        return
    port = args[0]

    log_f = open(LOG_NAME, "a", encoding="utf-8")
    log("=" * 60)
    log("Tarama basladi. Port: %s  Komut sayisi: %d" % (port, len(MAGICS)))
    print("\nTelsiz ACIK, ses %60 civari, kablo takili olmali.")
    if not auto:
        input("Hazirsaniz Enter'a basin...")

    hits = []
    echo_count = 0
    total = 0

    plan = [(BAUD_MAIN, True), (BAUD_MAIN, False)]
    if not quick:
        plan += [(b, True) for b in BAUD_OTHER]

    try:
        for baud, bytewise in plan:
            ser = serial.Serial(port, baud, timeout=0.1, write_timeout=1)
            # Pasif dinleme: telsiz kendiliginden bir sey gonderiyor mu?
            idle = read_for(ser, 1.0)
            mode = "bayt-bayt" if bytewise else "toplu"
            log("\n--- %d baud, %s gonderim ---  (bostayken gelen: %s)" % (baud, mode, hx(idle)))
            for i, (h, name) in enumerate(MAGICS):
                magic = bytes.fromhex(h)
                total += 1
                resp = attempt(ser, magic, bytewise)
                tag = "[%3d/%d]" % (i + 1, len(MAGICS))
                if resp:
                    if resp == magic or resp.startswith(magic):
                        echo_count += 1
                        log("%s %-24r %-22s -> YANKI (kablo gonderdigini geri okuyor)" % (tag, magic, name), also_print=False)
                    else:
                        hits.append((baud, mode, magic, name, resp))
                        log("\n*** CEVAP GELDI! ***")
                        log("  Hiz: %d  Gonderim: %s" % (baud, mode))
                        log("  Komut: %r  (%s)  [%s]" % (magic, hx(magic), name))
                        log("  Cevap: %s   '%s'" % (hx(resp), printable(resp)))
                        try:
                            ser.write(b"E")
                        except Exception:
                            pass
                        if not auto:
                            input("  Telsizi KAPATIP ACIN, sonra devam icin Enter'a basin...")
                        else:
                            time.sleep(1.5)
                        ser.reset_input_buffer()
                else:
                    sys.stdout.write("\r%s %d baud %-9s %-26s" % (tag, baud, mode, name[:26]))
                    sys.stdout.flush()
                time.sleep(GAP)
            ser.close()
            print()
    except KeyboardInterrupt:
        log("\nKullanici tarafindan durduruldu.")
    except Exception as e:
        log("\nPort hatasi: %s" % e)
        log("Port adini kontrol edin; baska bir program (CHIRP, CPS) portu kullaniyorsa kapatin.")

    log("\n" + "=" * 60)
    log("SONUC: %d deneme, %d cevap, %d yanki" % (total, len(hits), echo_count))
    if hits:
        log("Cevap veren komutlar:")
        for baud, mode, magic, name, resp in hits:
            log("  %d baud / %s / %r (%s) -> %s" % (baud, mode, magic, name, hx(resp)))
        log("\nBu log dosyasini (%s) paylasin; buradan programlayici yazilabilir." % LOG_NAME)
    elif echo_count > total * 0.8:
        log("Neredeyse her komut yanki dondu: kablo TX/RX'i kisa devre ediyor olabilir.")
    else:
        log("Telsiz hicbir bilinen komuta cevap vermedi.")
        log("Bu, telsizin bilinen protokollerin hicbirini kullanmadigini veya")
        log("bu porttan programlamanin kapali oldugunu gosterir.")
    log_f.close()


if __name__ == "__main__":
    main()

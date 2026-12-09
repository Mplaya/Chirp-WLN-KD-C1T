# WLN KD-C1T CHIRP Driver

**[Türkçe](#türkçe) · [English](#english)**

Geliştirici / Developed by **TA2BCE – Melih**

---

## Türkçe

Türkiye'de satılan **WLN KD-C1T** (Type-C şarjlı, PMR446, Türkçe sesli anonslu) telsizleri **Windows, macOS ve Linux**'ta **CHIRP** ile programlamak için bir sürücü modülü.

> 📻 **Amatör telsizle ilgileniyorsanız Amatör Telsiz Bankası uygulamamı da deneyin!**
>
> - 🎙️ **Online DMR ve EchoLink:** Telsize gerek kalmadan, internet üzerinden BrandMeister (DMR) ve EchoLink odalarında bas-konuş
> - 📍 **APRS, çevrimiçi ve çevrimdışı:** Canlı APRS haritası, internet üzerinden mesaj ve konum gönderme; internetsiz çalışan Sesli APRS
> - 🖼️ **SSTV gönder/çöz:** Resim gönderme ve gelen sinyali yakalayıp çözme, internetsiz
> - 📡 **Otomatik FT8 çözücü:** FT8 Radarı mikrofonla dinleyip otomatik çözer, internetsiz
> - 📝 **Amatör telsiz sınavına hazırlık:** Çalışma ve sınav modları, ilerleme takibi
> - 🔤 **Mors:** Eğitim ve pratik, mikrofondan ve kameradan çözme
> - 🗼 **Türkiye röle rehberi:** Liste, harita ve favoriler
> - 🛰️ **Uzay:** ISS ve canlı uydu takibi
> - 📒 **QSO defteri:** QSL kartları, ADIF aktarımı, görüşme haritası
> - 🧮 **14 teknik hesaplama:** Anten yapımı ve atölye rehberleri
>
> [**App Store (iOS)**](https://apps.apple.com/us/app/amat%C3%B6r-telsiz-bankas%C4%B1/id6769795559) · [**Google Play (Android)**](https://play.google.com/store/apps/details?id=com.mdev.telsizbankasi) · [mdev.tr/telsizbankasi](https://mdev.tr/telsizbankasi)

### Neden gerekli?

KD-C1T, CHIRP'te zaten bulunan WLN KD-C1 / Retevis RT22 ailesiyle aynı hafıza yapısını kullanıyor. Ama iki noktada farklı:

1. Programlama moduna KD-C1'in kullandığı `PROGRGS` komutuyla değil, **`TUOGRGS`** komutuyla giriyor.
2. CHIRP'in RT22 sürücüsünün gönderdiği ek `0x07` adımına cevap vermiyor.

Bu yüzden CHIRP'teki KD-C1, RT22, RT622, BF-888S ve ZT-X6 profilleri, hatta internetteki KD-C1 yazılımları sadece `No response from radio` hatası veriyor. Telsizin LED'i de hiç yanmıyor.

Bu sürücü, üreticinin Türkiye sürümü programlama yazılımındaki (KDC1_TU 1.05) protokolü birebir uyguluyor.

### Özellikler

- 16 kanalın okunması ve yazılması: frekans, CTCSS/DCS tonları, Narrow/Wide, güç, tarama listesi, Busy Lock
- Ayarlar: squelch, zaman aşımı (TOT), sesli anons (Kapalı / Türkçe / İngilizce), VOX, pil tasarrufu, bip sesi, PF2 tuşu
- Lisanslı amatör telsiz operatörleri için 430–440 MHz modeli

### Gerekenler

- **Programlama kablosu:** 2 pinli Kenwood (K1) USB programlama kablosu (PL2303, CH340 ya da FTDI çipli). Baofeng UV-5R'ın kablosuyla aynıdır.
  > ⚠️ **Type-C girişi sadece şarj içindir.** Programlama kulaklık girişinden (K1) yapılır.
- **CHIRP:** [CHIRP-next](https://chirpmyradio.com/projects/chirp/wiki/Download) (Windows / macOS / Linux)

### Kurulum ve kullanım

1. `wln_kdc1t.py` dosyasını indirin.
2. CHIRP'te **Help → Enable Developer Functions** seçeneğini işaretleyin.
3. **File → Load Module** ile `wln_kdc1t.py` dosyasını seçin.
   > Modül kalıcı olarak yüklenmez, CHIRP'i her açtığınızda bu adımı tekrarlamanız gerekir.
4. Telsizi kapatın, K1 fişini kulaklık girişine **sonuna kadar** takın ve telsizi açın.
5. **Radio → Download from Radio** menüsünde şunları seçin:
   - **Vendor:** WLN
   - **Model:** KD-C1T
   - **Port:** Windows'ta `COMx`, macOS'ta `/dev/cu.usbserial-…`
6. **Herhangi bir şey yazmadan önce indirdiğiniz dosyayı `.img` olarak kaydedin.** Bu sizin yedeğiniz olur.
7. Değişikliklerinizi yapıp **Radio → Upload to Radio** ile telsize yazın.

### CHIRP'te tonlar nasıl görünür?

| Üretici yazılımı | CHIRP |
|---|---|
| DEC 107.2 / ENC 107.2 | Tone Mode **TSQL**, Tone Squelch **107.2** |
| D466N / D466N | Tone Mode **DTCS**, DTCS **466**, Polarity **NN** |
| Off / Off | Tone Mode boş |

"Tone" ve "RX DTCS" sütunlarının boş olması normaldir. Bu sütunlar yalnızca gönderiş ve alışta farklı tonlar kullanıldığında dolar.

### Amatör bant (yalnızca lisanslı operatörler)

Model listesinde ayrı bir **KD-C1T (430-440 HAM)** seçeneği bulunur. Bu model PMR446'ya ek olarak **430–440 MHz** amatör bandına da izin verir.

Bu model gerçek telsizde test edildi: 433 MHz'e ayarlanan KD-C1T, bir Baofeng ile sorunsuz alış ve gönderiş yaptı.

- Bu bant **yalnızca amatör telsiz lisansı olanlar içindir**, lisanssız kullanıcılar PMR446'da kalmalıdır.
- Amatör bantta yayın yaparken çağrı işaretinizi vermeyi unutmayın.
- Frekans değişse de çıkış gücü aynı kalır, yani menzil artmaz.

### Notlar

- **PMR446:** Standart **KD-C1T** modeli PMR446 kanallarıyla (446.00625 – 446.19375 MHz) sınırlıdır. Türkiye'de PMR446 için yasal güç sınırı 0.5 W'tır ve bu sürümde "High" zaten en yüksek seviyedir. Güç ayarı programlanabilir hafızada bulunmadığı için yazılımla artırılamaz.
- **Sesli anons:** Türkçe firmware bu ayarı baytın yalnızca son 2 bitinde tutar. Üreticinin yazılımı Türkçe anonsu "Chinese" olarak gösterir. CHIRP'te bu seçenek **Turkish** olarak görünür.
- **VOX:** "Vox" kutusu işaretli olsa bile **VOX Level** "OFF" ise VOX çalışmaz.
- **Üretici yazılımı "Can not find the file setting.ini!" hatası veriyorsa:** Klasörü `C:\KDC1` gibi Türkçe karakter ve boşluk içermeyen bir yola taşıyın. Program, klasör adında "İ", "ş", "ğ" gibi harfler olduğunda kendi dosyasını bulamaz.

### Test durumu

| Özellik | Durum |
|---|---|
| Gerçek telsizden okuma | ✅ Doğrulandı: 16 kanal ve ayarlar üreticinin yazılımıyla birebir aynı |
| Gerçek telsize yazma | ✅ Doğrulandı: squelch değiştirilip yazıldı, tekrar okunduğunda yeni değer geldi |
| 430–440 MHz modeli | ✅ Doğrulandı: 433 MHz'de bir Baofeng ile sorunsuz alış ve gönderiş |

Gerçek telsizle yaptığınız denemelerin sonuçlarını **Issues** bölümünden paylaşabilirsiniz.

### Testleri çalıştırma

```bash
git clone https://github.com/kk7ds/chirp.git
pip install pyserial
python3 tests/test_driver.py chirp
python3 tests/test_real_image.py chirp
```

- `tests/test_driver.py`: Sahte bir KD-C1T (`tests/fake_kdc1t.py`) üzerinde CHIRP'in kendi KD-C1 sürücüsünün başarısız olduğunu, bu sürücüyle ise okuma, yazma ve amatör bant doğrulamasının çalıştığını test eder.
- `tests/test_real_image.py`: Gerçek bir telsizden alınmış dosyayla (`tests/images/WLN_KD-C1T.img`) kanalların ve ayarların doğru çözüldüğünü test eder.

### Ek araç: protokol tarayıcı

`tools/protocol_scan.py`, bilinmeyen bir telsize CHIRP'in tüm sürücülerinden çıkarılmış ~125 programlama komutunu 7 farklı hızda gönderip hangisine cevap verdiğini bulur. Telsize hiçbir ayar yazmaz.

```bash
pip install pyserial
python3 tools/protocol_scan.py COM1                    # Windows
python3 tools/protocol_scan.py /dev/cu.usbserial-120   # macOS
```

### Geliştirici

**Melih – TA2BCE**

📻 [Amatör Telsiz Bankası](https://mdev.tr/telsizbankasi): Online DMR ve EchoLink, çevrimiçi/çevrimdışı APRS, SSTV, otomatik FT8 çözücü, sınav hazırlık, Mors, Türkiye röle rehberi ve QSO defteri tek uygulamada.
[App Store](https://apps.apple.com/us/app/amat%C3%B6r-telsiz-bankas%C4%B1/id6769795559) · [Google Play](https://play.google.com/store/apps/details?id=com.mdev.telsizbankasi)

73 de TA2BCE

---

## English

A CHIRP driver module for programming the **WLN KD-C1T** (Type-C charging, PMR446, Turkish voice prompts, sold in Turkey) on **Windows, macOS and Linux**.

> 🌍 **Into ham radio? Give my Ham Radio Bank app a try!**
>
> - 🎙️ **Online DMR and EchoLink:** Push-to-talk in BrandMeister (DMR) and EchoLink rooms over the internet, no radio needed
> - 📍 **APRS, online and offline:** Send APRS messages and position reports online; Voice APRS works fully offline
> - 🖼️ **SSTV encode/decode:** Send pictures and capture and decode incoming signals, offline
> - 📡 **Automatic FT8 decoder:** FT8 Radar listens through the microphone and decodes automatically, offline
> - 🔤 **Morse:** Training and practice, decoding from the microphone and the camera
> - 🗼 **Worldwide repeater directory:** List and map views
> - 🛰️ **Space:** ISS and live satellite tracking
> - 📒 **QSO logbook:** QSL cards, ADIF transfer, QSO map
> - 🧮 **14 field calculations:** Antenna building guides and workshop tools
>
> [**App Store (iOS)**](https://apps.apple.com/app/id6791782004) · [**Google Play (Android)**](https://play.google.com/store/apps/details?id=com.mdev.hamradiobank) · [mdev.tr/hamradiobank](https://mdev.tr/hamradiobank)

### Why is it needed?

The KD-C1T uses the same memory layout as the WLN KD-C1 / Retevis RT22 family that CHIRP already supports. It differs in two ways:

1. It enters programming mode with the magic **`TUOGRGS`** instead of the KD-C1's `PROGRGS`.
2. It does not answer the extra `0x07` step that CHIRP's RT22 driver sends.

Because of this, CHIRP's KD-C1, RT22, RT622, BF-888S and ZT-X6 profiles, and the KD-C1 programming software found online, all fail with `No response from radio`. The radio's LED never even blinks.

This driver implements the exact protocol used by the vendor's Turkish programming software (KDC1_TU 1.05).

### Features

- Read and write all 16 channels: frequency, CTCSS/DCS tones, narrow/wide, power, scan list, busy lock
- Settings: squelch, time-out timer, voice prompts (Off / Turkish / English), VOX, battery save, beep, PF2 key
- 430–440 MHz model for licensed amateur radio operators

### Requirements

- **Programming cable:** A 2-pin Kenwood (K1) USB programming cable (PL2303, CH340 or FTDI chip). It is the same cable used for the Baofeng UV-5R.
  > ⚠️ **The Type-C port is for charging only.** Programming goes through the earpiece (K1) jack.
- **CHIRP:** [CHIRP-next](https://chirpmyradio.com/projects/chirp/wiki/Download) (Windows / macOS / Linux)

### Installation and use

1. Download `wln_kdc1t.py`.
2. In CHIRP, enable **Help → Enable Developer Functions**.
3. Use **File → Load Module** and pick `wln_kdc1t.py`.
   > The module is not installed permanently. Repeat this step every time you start CHIRP.
4. Turn the radio off, push the K1 plug **all the way** into the earpiece jack, then turn the radio on.
5. Use **Radio → Download from Radio** and select:
   - **Vendor:** WLN
   - **Model:** KD-C1T
   - **Port:** `COMx` on Windows, `/dev/cu.usbserial-…` on macOS
6. **Before uploading anything, save the downloaded image as an `.img` file.** This is your backup.
7. Make your changes and write them with **Radio → Upload to Radio**.

### How tones appear in CHIRP

| Vendor software | CHIRP |
|---|---|
| DEC 107.2 / ENC 107.2 | Tone Mode **TSQL**, Tone Squelch **107.2** |
| D466N / D466N | Tone Mode **DTCS**, DTCS **466**, Polarity **NN** |
| Off / Off | Tone Mode empty |

Empty "Tone" and "RX DTCS" columns are normal. They are only filled when transmit and receive use different tones.

### Amateur band (licensed operators only)

The model list includes a separate **KD-C1T (430-440 HAM)** entry. In addition to PMR446, it allows the **430–440 MHz** amateur band.

This model has been tested on a real radio: a KD-C1T set to 433 MHz transmitted and received without problems with a Baofeng.

- This band is **for licensed amateur radio operators only**. Unlicensed users must stay on PMR446.
- Remember to identify with your callsign when transmitting on the amateur band.
- Changing the frequency does not change the output power, so it does not increase range.

### Notes

- **PMR446:** The standard **KD-C1T** model is limited to the PMR446 channels (446.00625 – 446.19375 MHz). The legal PMR446 power limit is 0.5 W, and "High" is already the highest level on this version. The power level is not stored in the programmable memory, so software cannot raise it.
- **Voice prompts:** The Turkish firmware keeps this setting in the low 2 bits of its byte. The vendor software labels the Turkish prompts as "Chinese". CHIRP shows them as **Turkish**.
- **VOX:** Even when the "Vox" box is ticked, VOX does not work while **VOX Level** is "OFF".
- **If the vendor software says "Can not find the file setting.ini!":** Move its folder to a path without Turkish characters or spaces, such as `C:\KDC1`. The program cannot find its own files when the folder name contains letters like "İ", "ş" or "ğ".

### Test status

| Feature | Status |
|---|---|
| Reading from a real radio | ✅ Verified: all 16 channels and settings match the vendor software |
| Writing to a real radio | ✅ Verified: squelch was changed and uploaded, and a fresh read returned the new value |
| 430–440 MHz model | ✅ Verified: transmit and receive on 433 MHz with a Baofeng |

Please share your results with real radios in **Issues**.

### Running the tests

```bash
git clone https://github.com/kk7ds/chirp.git
pip install pyserial
python3 tests/test_driver.py chirp
python3 tests/test_real_image.py chirp
```

- `tests/test_driver.py`: On an emulated KD-C1T (`tests/fake_kdc1t.py`), checks that CHIRP's stock KD-C1 driver fails and that this driver reads, writes and validates the amateur band correctly.
- `tests/test_real_image.py`: Checks that channels and settings decode correctly from an image downloaded from a real radio (`tests/images/WLN_KD-C1T.img`).

### Extra tool: protocol scanner

`tools/protocol_scan.py` sends ~125 programming-mode commands, extracted from all CHIRP drivers, to an unknown radio at 7 different baud rates and reports which one it answers. It never writes settings to the radio.

```bash
pip install pyserial
python3 tools/protocol_scan.py COM1                    # Windows
python3 tools/protocol_scan.py /dev/cu.usbserial-120   # macOS
```

### Author

**Melih – TA2BCE**

🌍 [Ham Radio Bank](https://mdev.tr/hamradiobank): Online DMR and EchoLink, online/offline APRS, SSTV, an automatic FT8 decoder, Morse, a worldwide repeater directory and a QSO logbook in one app.
[App Store](https://apps.apple.com/app/id6791782004) · [Google Play](https://play.google.com/store/apps/details?id=com.mdev.hamradiobank)

73 de TA2BCE

---

## Lisans / License

GPL, CHIRP ile aynı lisans / the same license as CHIRP (see `LICENSE`). Copyright © 2026 Melih, TA2BCE.

Bu sürücü CHIRP'in KD-C1 / RT22 sürücüsü üzerine kuruludur; CHIRP projesine ve katkıda bulunanlara teşekkürler. / This driver builds on CHIRP's KD-C1 / RT22 driver. Thanks to the CHIRP project and its contributors.

# Copyright 2026 Melih, TA2BCE <https://mdev.tr>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 2 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.

"""CHIRP driver for the WLN KD-C1T (Type-C charging, PMR446 version with
Turkish voice prompts, sold in Turkey).

The radio uses the same memory layout as the WLN KD-C1 / Retevis RT22
family, but it only enters programming mode with the magic "TUOGRGS"
(the KD-C1 uses "PROGRGS"), and it does not answer the extra 0x07 step
that the RT22 driver sends.  Because of that, CHIRP's KD-C1 driver gets
"No response from radio" on this model.

Protocol (taken from the vendor's KDC1_TU 1.05 programming software):
    9600 8N1
    -> "TUOGRGS"              <- 0x06       (up to 10 tries)
    -> 0x02                   <- 8-byte ident
    -> 0x06                   <- 0x06 (ignored by the vendor software)
    read : -> "R" hi lo 0x40  <- "W" hi lo 0x40 + 64 bytes, -> 0x06 <- 0x06
    write: -> "W" hi lo 0x10 + 16 bytes                       <- 0x06
    0x0000-0x03FF is read; writes use the same ranges as CHIRP's RT22 driver.

Use: CHIRP -> Help -> Enable Developer Functions, then File -> Load Module,
and pick this file.  Then Radio -> Download from Radio, Vendor "WLN",
Model "KD-C1T".

Author: Melih, TA2BCE
    Amatör Telsiz Bankası  https://mdev.tr/telsizbankasi
    Ham Radio Bank         https://mdev.tr/hamradiobank
"""

import logging
import struct
import time

from chirp import chirp_common, directory, errors, memmap, util
from chirp.drivers import retevis_rt22
from chirp.settings import RadioSetting, RadioSettingGroup, \
    RadioSettingValueBoolean, RadioSettingValueList, RadioSettingValueString

LOG = logging.getLogger(__name__)

MAGIC = b"TUOGRGS"
CMD_ACK = b"\x06"
CHAR_DELAY = 0.005

# The vendor software keeps a 6-character read/write password at 0x0360
# (one byte per character: 0-9 -> 0x00-0x09, A-Z -> 0x0A-0x23, 0xFF = unset).
# Only the vendor software checks it; the radio itself does not, so CHIRP
# can always read and write. Clearing it (0xFF) removes the prompt from the
# vendor software too.
PW_ADDR = 0x0360
PW_LEN = 6


# Voice prompts: the KD-C1T firmware keeps the language in the low two bits
# of 0x012F (the vendor software masks with 0x03 and preserves the upper
# bits; the radios ship with 0xFD there). The vendor software calls value 1
# "Chinese", but on this Turkish firmware it gives Turkish prompts.
VOICE_TR_LIST = ["Off", "Turkish", "English"]


def _decode_password(raw):
    out = ""
    for b in raw:
        if b < 10:
            out += chr(0x30 + b)
        elif b < 36:
            out += chr(0x41 + b - 10)
        else:
            break
    return out


def _send(serial, data):
    for i in range(len(data)):
        time.sleep(CHAR_DELAY)
        serial.write(data[i:i + 1])


def _exit_programming_mode(radio):
    try:
        radio.pipe.write(b"E")
    except Exception:
        pass


def _enter_programming_mode(radio):
    serial = radio.pipe
    ack = b""
    for attempt in range(10):
        _send(serial, MAGIC)
        ack = serial.read(1)
        if ack == CMD_ACK:
            break
        LOG.debug("Program mode attempt %i got %r", attempt + 1, ack)
    else:
        if not ack:
            raise errors.RadioNoResponse()
        raise errors.RadioError("Radio did not accept program mode. "
                                "Power cycle the radio and try again.")

    _send(serial, b"\x02")
    ident = serial.read(8)
    if len(ident) != 8:
        _exit_programming_mode(radio)
        raise errors.RadioError("Radio did not send its identification "
                                "(got %i bytes)" % len(ident))
    LOG.info("Radio ident:\n%s", util.hexprint(ident))

    _send(serial, CMD_ACK)
    ack = serial.read(1)
    # The vendor software reads this byte but does not check it.
    LOG.debug("Ident ack: %r", ack)
    return ident


def _read_block(radio, addr, size):
    serial = radio.pipe
    cmd = struct.pack(">cHB", b"R", addr, size)
    expected = b"W" + cmd[1:]
    for attempt in range(3):
        _send(serial, cmd)
        resp = serial.read(4 + size)
        if len(resp) == 4 + size and resp[:4] == expected:
            break
        LOG.debug("Block %04x attempt %i bad response:\n%s",
                  addr, attempt + 1, util.hexprint(resp))
    else:
        _exit_programming_mode(radio)
        raise errors.RadioError("Failed to read block at %04x" % addr)
    _send(serial, CMD_ACK)
    serial.read(1)  # ack, not checked by the vendor software either
    return resp[4:]


def _write_block(radio, addr, size):
    serial = radio.pipe
    data = radio.get_mmap()[addr:addr + size]
    cmd = struct.pack(">cHB", b"W", addr, size) + data
    LOG.debug("Writing:\n%s", util.hexprint(cmd))
    for attempt in range(3):
        _send(serial, cmd)
        if serial.read(1) == CMD_ACK:
            return
    _exit_programming_mode(radio)
    raise errors.RadioError("Radio did not accept block at %04x" % addr)


def do_download(radio):
    ident = _enter_programming_mode(radio)
    status = chirp_common.Status()
    status.msg = "Cloning from radio"
    status.max = radio._memsize
    data = b""
    for addr in range(0, radio._memsize, radio._block_size):
        status.cur = addr + radio._block_size
        radio.status_fn(status)
        data += _read_block(radio, addr, radio._block_size)
    _exit_programming_mode(radio)
    LOG.info("Downloaded %i bytes from radio ident %r", len(data), ident)
    return memmap.MemoryMapBytes(data)


def do_upload(radio):
    _enter_programming_mode(radio)
    status = chirp_common.Status()
    status.msg = "Uploading to radio"
    status.max = radio._memsize
    for start, end, size in radio._ranges:
        for addr in range(start, end, size):
            status.cur = addr + size
            radio.status_fn(status)
            _write_block(radio, addr, size)
    _exit_programming_mode(radio)


@directory.register
class KDC1TRadio(retevis_rt22.KDC1):
    """WLN KD-C1T (PMR446, Type-C, Turkish firmware)"""
    VENDOR = "WLN"
    MODEL = "KD-C1T"
    BAUD_RATE = 9600
    # RT22 ranges plus the vendor-software password block at 0x0360.
    _ranges = retevis_rt22.RT22Radio._ranges + [(0x0360, 0x0370, 0x10)]

    @classmethod
    def get_prompts(cls):
        rp = chirp_common.RadioPrompts()
        rp.experimental = (
            "KD-C1T support is new. Download first and save the image "
            "as a backup before you upload anything.")
        rp.pre_download = (
            "1. Turn the radio off.\n"
            "2. Plug the K1 (2-pin) programming cable fully into the "
            "earpiece jack (the Type-C port is charging only).\n"
            "3. Turn the radio on.\n"
            "4. Click OK.")
        rp.pre_upload = rp.pre_download
        return rp

    def get_features(self):
        rf = super().get_features()
        # This is the PMR446 version: the radio itself only accepts the
        # PMR446 channels (446.00625 - 446.19375 MHz).
        rf.valid_bands = [(446000000, 446200000)]
        # Factory channels use non-standard codes such as D123N
        rf.valid_dtcs_codes = chirp_common.ALL_DTCS_CODES
        return rf

    @classmethod
    def match_model(cls, filedata, filename):
        return False

    def _password(self):
        raw = self.get_mmap()[PW_ADDR:PW_ADDR + PW_LEN]
        return _decode_password(raw)

    def _replace_voice_setting(self, top):
        raw = int(self._memobj.settings.voice)
        idx = raw & 0x03
        options = list(VOICE_TR_LIST)
        if idx >= len(options):
            options.append("Unknown (%i)" % idx)
        rs = RadioSetting("voice", "Voice Prompts",
                          RadioSettingValueList(options, current_index=idx))
        rs.set_doc("Language of the spoken prompts. The vendor software "
                   "labels the Turkish setting as \"Chinese\".")
        for group in top:
            elements = getattr(group, "_elements", {})
            if "voice" in elements:
                elements["voice"] = rs

    def get_settings(self):
        # The parent driver reads the whole voice byte (0xFD on these
        # radios) and logs an error; give it only the low two bits while it
        # builds the settings, then put the original byte back.
        raw = int(self._memobj.settings.voice)
        self._memobj.settings.voice = raw & 0x03
        try:
            top = super().get_settings()
        finally:
            self._memobj.settings.voice = raw
        self._replace_voice_setting(top)
        group = RadioSettingGroup("password", "R/W Password")
        current = self._password()
        val = RadioSettingValueString(0, PW_LEN, current or "", autopad=False)
        val.set_mutable(False)
        rs = RadioSetting("pw_current", "Current password (vendor software)",
                          val)
        rs.set_doc("Password the vendor KDC1_TU software asks for. "
                   "Empty means no password is set.")
        group.append(rs)
        rs = RadioSetting("pw_clear", "Remove password on next upload",
                          RadioSettingValueBoolean(False))
        rs.set_doc("Clears the read/write password so the vendor software "
                   "stops asking for it. CHIRP never needs the password.")
        group.append(rs)
        top.append(group)
        return top

    def set_settings(self, settings):
        others = []
        for element in settings:
            # Note: RadioSetting is a subclass of RadioSettingGroup.
            if not isinstance(element, RadioSetting):
                if element.get_name() == "password":
                    for item in element:
                        if item.get_name() == "pw_clear" and bool(item.value):
                            self._mmap[PW_ADDR] = b"\xFF" * PW_LEN
                            LOG.info("R/W password cleared in image")
                else:
                    self.set_settings(element)
                continue
            if element.get_name() == "voice":
                options = element.value.get_options()
                idx = options.index(str(element.value))
                raw = int(self._memobj.settings.voice)
                self._memobj.settings.voice = (raw & 0xFC) | (idx & 0x03)
                continue
            others.append(element)
        if others:
            super().set_settings(others)

    def sync_in(self):
        try:
            self._mmap = do_download(self)
        except errors.RadioError:
            raise
        except Exception:
            LOG.exception("Unexpected error during download")
            raise errors.RadioError("Unexpected error communicating "
                                    "with the radio")
        self.process_mmap()

    def sync_out(self):
        try:
            do_upload(self)
        except errors.RadioError:
            raise
        except Exception:
            LOG.exception("Unexpected error during upload")
            raise errors.RadioError("Unexpected error communicating "
                                    "with the radio")


@directory.register
class KDC1THamRadio(KDC1TRadio):
    """WLN KD-C1T, 70 cm amateur band (licensed operators)"""
    MODEL = "KD-C1T (430-440 HAM)"

    @classmethod
    def get_prompts(cls):
        rp = super().get_prompts()
        rp.experimental = (
            "For licensed amateur radio operators only. Frequencies outside "
            "PMR446 are limited to the 430-440 MHz amateur band (tested on "
            "433 MHz with a real KD-C1T). Keep a backup image of the "
            "original channels.")
        return rp

    def get_features(self):
        rf = super().get_features()
        rf.valid_bands = [(430000000, 440000000), (446000000, 446200000)]
        return rf

"""Tests of the media converter, on every picture, track and sample of the real game files.

The expected side does not use the converter's modules: pictures are drawn again by ports of the original
blitters, a track is played by a port of the AIL sequencer interrupt, and the files are read back by Pillow,
the wave module and a MIDI reader of this file.

    python tools/media_convert/test_media_convert.py [-k NAME]
"""
from __future__ import annotations

import io
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import convert  # noqa: E402
import midi  # noqa: E402

for _d in ("cut_content", "decoders", "shared_cache"):
    sys.path.insert(0, str(HERE.parent / _d))
import shared_cache  # noqa: E402
from dat_header_parser import parse_dat_header  # noqa: E402

GAME = shared_cache.game_dir()


def archive(name: str) -> list[bytes]:
    raw = (GAME / name).read_bytes()
    return [raw[e["start"]:e["end"]] for e in parse_dat_header(GAME / name)["entries"]]


def cut(blob: bytes, table: int, count: int) -> list[bytes]:
    offs = list(struct.unpack_from(f"<{count}I", blob, table))
    return [blob[a:b] for a, b in zip(offs, offs[1:] + [len(blob)])]


FDOTHER = archive("FDOTHER.DAT")


# ---------------------------------------------------------------- the original blitters
def rle(b: bytes, at: int, w: int, h: int) -> list[int | None]:
    """fd2_rle_blit_sprite 0x4E63D and fd2_tile_blit_24x24_passthrough 0x4DEDA; None = not drawn."""
    out: list[int | None] = []
    for _ in range(h):
        row: list[int | None] = []
        while len(row) != w:
            assert len(row) < w, "a command runs past the row"
            op, n = b[at] >> 6, (b[at] & 0x3F) + 1
            at += 1
            if op == 0:
                row += [b[at]] * n
                at += 1
            elif op == 1:
                row += [None, b[at]] * n
                at += 1
            elif op == 2:
                assert at + n <= len(b)
                row += b[at:at + n]
                at += n
            else:
                row += [None] * n
        out += row
    assert at == len(b), "the picture does not end where its data ends"
    return out


def runs(b: bytes, at: int, w: int, h: int) -> list[int | None]:
    """fd2_decode_dialog_pixel_byte 0x4E916, drawn by fd2_blit_sprite_with_decoded_pixels 0x4E85B (0 is skipped)
    or by fd2_dialog_sprite_blit_normal 0x4E8AF."""
    out: list[int] = []
    while len(out) < w * h:
        if b[at] > 0xC0:
            out += [b[at + 1]] * (b[at] - 0xC0)
            at += 2
        else:
            out.append(b[at])
            at += 1
    assert len(out) == w * h and at == len(b), "the picture does not end where its data ends"
    return [p or None for p in out]


def raw(b: bytes, at: int, w: int, h: int) -> list[int | None]:
    """fd2_blit_sprite_with_stride_loop 0x4E9FF (0 is skipped) or fd2_blit_sprite_raw_with_header 0x4E9BB."""
    assert len(b) == at + w * h
    return [p or None for p in b[at:]]


def sized(blit, b: bytes, at: int = 0):
    w, h = struct.unpack_from("<2H", b, at)
    return w, h, blit(b, at + 4, w, h)


def tile(b: bytes):
    return 24, 24, rle(b, 0, 24, 24)


# Which blitter draws a picture, by the calls in src/; {last item of a range: blitter}.
UI = {0x13: raw, 0x16: runs, 0x1E: raw, 0x34: rle, 0x43: raw, 0x5B: runs, 0x5C: raw, 0x5D: rle, 0x76: runs, 0x89: rle}
TOWN = {0x00: rle, 0x01: runs, 0x0A: raw, 0x0E: runs, 0x0F: raw}
SHEETS = {0x02: {0x4D: raw}, 0x05: UI, 0x06: {0x7C: runs, 0x7D: raw, 0xE5: runs}, 0x07: {6: rle}, 0x09: {0x0B: runs},
          0x0C: {**TOWN, 0x16: runs, 0x1B: rle}, 0x0D: {**TOWN, 0x1B: runs}, 0x0E: {**TOWN, 0x16: runs, 0x1F: rle},
          0x1D: {**TOWN, 0x16: runs, 0x17: rle}, 0x3F: {**TOWN, 0x16: runs, 0x1D: rle}}
SINGLE = {**{e: rle for e in (0x0B, 0x10, 0x11, 0x23, 0x24, 0x28, 0x29, 0x2A, 0x2E, 0x2F, 0x38, 0x3B, 0x3C, 0x3D, 0x3E,
                              *range(0x45, 0x4C), 0x61, 0x62, 0x64)}, 0x0A: runs, 0x0F: raw, 0x37: raw}
ANIM_SHEETS = (*range(0x12, 0x1D), 0x1E, 0x20, 0x21, 0x22, 0x25, 0x26, 0x27, 0x2B, 0x2C, 0x2D, 0x36, 0x3A,
               *range(0x41, 0x45), 0x4F)
BANKS = (0x1F, *range(0x30, 0x36), 0x40, 0x4D, 0x4E, *range(0x50, 0x60))
NOT_MEDIA = (0x00, 0x03, 0x08, 0x39, 0x4C, 0x63, 0x65, 0x66)           # palettes and the remap tables
PALETTES = {**{(0x07, i): 0x08 for i in range(7)}, **{(e,): 0x65 for e in range(0x45, 0x4A)}, (0x4A,): 0x4C, (0x4B,): 0x4C,
            (0x64,): 0x63, **{(0x3A, i): 0x39 for i in range(20)}}


def fdother_items(e: int) -> list[bytes]:
    b = FDOTHER[e]
    if b[:6] == b"LLLLLL":
        n = (struct.unpack_from("<I", b, 6)[0] - 6) // 4
        items = cut(b, 6, n)
        assert items[-1] == b""                         # the last offset is the end of the data
        return items[:-1]
    if b[:4] == b"LMI1":
        return cut(b, 6, struct.unpack_from("<H", b, 4)[0])
    if e == 0x02:
        return cut(b, 0, struct.unpack_from("<I", b)[0] // 4)
    return cut(b, 8, b[0])


def pictures():
    """(file, index, FDOTHER.DAT entry of the palette, (width, height, pixels)) of every picture."""
    for e, blit in SINGLE.items():
        yield "FDOTHER.DAT", (e,), PALETTES.get((e,), 0), sized(blit, FDOTHER[e])
    for e, spans in SHEETS.items():
        items = fdother_items(e)
        assert len(items) == max(spans) + 1
        for i, b in enumerate(items):
            blit = spans[min(k for k in spans if k >= i)]
            yield "FDOTHER.DAT", (e, i), PALETTES.get((e, i), 0), sized(blit, b)
    for e in ANIM_SHEETS:
        for i, b in enumerate(fdother_items(e)):
            yield "FDOTHER.DAT", (e, i), PALETTES.get((e, i), 0), sized(rle, b, 9)
    for e in (0x01, 0x60):
        for i, b in enumerate(cut(FDOTHER[e], 6, struct.unpack_from("<H", FDOTHER[e], 4)[0])):
            yield "FDOTHER.DAT", (e, i), 0, tile(b)
    for i, b in enumerate(archive("TITLE.DAT")):
        yield "TITLE.DAT", (i,), 0x08, sized(rle, b)
    for name in ("BG.DAT", "TAI.DAT"):
        for i, b in enumerate(archive(name)):
            yield name, (i,), 0, sized(rle, b)
    for i, b in enumerate(archive("DATO.DAT")):
        for f, d in enumerate(cut(b, 0, 4)):
            yield "DATO.DAT", (i, f), 0, sized(runs, d)
    for i, b in enumerate(archive("FIGANI.DAT")):
        if len(b) > 3:
            for f, d in enumerate(cut(b, 8, b[0])):
                yield "FIGANI.DAT", (i, f), 0, sized(rle, d, 9)
    for s, b in enumerate(archive("FDSHAP.DAT")[::2]):
        for i, d in enumerate(cut(b, 6, struct.unpack_from("<H", b, 4)[0])):
            yield "FDSHAP.DAT", (s, i), 0, tile(d)
    icons = (GAME / "FDICON.B24").read_bytes()
    n = struct.unpack_from("<H", icons, 4)[0]
    for i, d in enumerate(cut(icons, 6, n + 1)[:n]):
        yield "FDICON.B24", divmod(i, 12), 0, tile(d)


def vga(entry: int) -> list[tuple[int, ...]]:
    """The colours of a palette entry: 6-bit DAC levels spread over 0..255."""
    b = FDOTHER[entry]
    return [tuple(v * 4 + v // 16 for v in b[3 * i:3 * i + 3]) for i in range(256)]


class Pictures(unittest.TestCase):
    def test_every_picture_reads_back_as_the_blitter_draws_it(self):
        colours = {p: vga(p) for p in (0x00, 0x08, 0x39, 0x4C, 0x63, 0x65)}
        count = 0
        for name, index, palette, (w, h, want) in pictures():
            made = convert.convert(name, *index)
            self.assertEqual(made.suffix, ".png")
            image = Image.open(io.BytesIO(made.data))
            self.assertEqual((image.mode, image.size), ("P", (w, h)), (name, index))
            pal = image.getpalette("RGB")
            self.assertEqual([tuple(pal[3 * i:3 * i + 3]) for i in range(256)], colours[palette], (name, index))
            clear, pixels = image.info.get("transparency"), image.tobytes()
            clear = clear.index(0) if isinstance(clear, bytes) else clear
            self.assertEqual([None if p == clear else p for p in pixels], want, (name, index))
            count += 1
        self.assertTrue(count)

    def test_pictures_drawn_without_transparency_have_no_pixel_of_value_0(self):
        """So "0 is not drawn" holds for every raw and run-encoded picture, whichever blitter draws it."""
        opaque = {(0x05, i) for i in (*range(0x01, 0x1F), *range(0x35, 0x44), 0x5C)} | {(0x0A,), (0x0F,), (0x37,)}
        opaque |= {(e, i) for e in (0x0C, 0x0D, 0x0E, 0x1D, 0x3F) for i in (1, 2, *range(0x0B, 0x17))}
        seen = 0
        for name, index, _, (_, _, pixels) in pictures():
            if name == "DATO.DAT" or name == "FDOTHER.DAT" and index in opaque:
                self.assertNotIn(None, pixels, (name, index))
                seen += 1
        self.assertEqual(seen, 4 * len(archive("DATO.DAT")) + len(opaque))

    def test_a_palette_can_be_named(self):
        made = convert.convert("FDOTHER.DAT", 0x61, palette=0x65)
        pal = Image.open(io.BytesIO(made.data)).getpalette("RGB")
        self.assertEqual([tuple(pal[3 * i:3 * i + 3]) for i in range(256)], vga(0x65))
        with self.assertRaises(convert.CannotConvert):
            convert.convert("FDOTHER.DAT", 0x61, palette=0x62)

    def test_every_glyph_is_the_text_colour_over_its_shadow(self):
        """fd2_blit_glyph_1bpp_with_outline: a set bit is drawn in the fill colour, the pixels below and
        below-left of it in the shadow colour; the left column and the bottom row are outside the 16x16 cell."""
        colours = vga(0)
        for g in range(len(FDOTHER[4]) // 32):
            cells: dict[tuple[int, int], int] = {}
            for y, row in enumerate(struct.unpack_from(">16H", FDOTHER[4], 32 * g)):
                for x in range(16):
                    if row & 0x8000 >> x:
                        cells.update({(x, y): 0xCD, (x, y + 1): 0x4C, (x - 1, y + 1): 0x4C})
            image = Image.open(io.BytesIO(convert.convert("FDOTHER.DAT", 0x04, g).data)).convert("RGBA")
            self.assertEqual(image.size, (17, 17))
            got = {(i % 17 - 1, i // 17): p for i, p in enumerate(image.get_flattened_data()) if p[3]}
            self.assertEqual(got, {k: (*colours[c], 255) for k, c in cells.items()}, hex(g))

    def test_the_windows_icon(self):
        made = convert.convert("FLAME.ICO")
        want = Image.open(io.BytesIO((GAME / "flame.ico").read_bytes())).convert("RGBA")
        got = Image.open(io.BytesIO(made.data)).convert("RGBA")
        self.assertEqual(got.size, (32, 32))
        clean = lambda im: [p if p[3] else None for p in im.get_flattened_data()]  # noqa: E731
        self.assertEqual(clean(got), clean(want))


def shown(image: Image.Image) -> list:
    """The pixels of a picture; the colour under a transparent one does not matter."""
    return [p if p[3] else None for p in image.get_flattened_data()]


class Sheets(unittest.TestCase):
    """Several pictures of one file in one PNG."""

    def image(self, name: str, *index, **how) -> Image.Image:
        return Image.open(io.BytesIO(convert.convert(name, *index, **how).data)).convert("RGBA")

    def test_map_tiles_touch_in_rows_of_the_given_length(self):
        made = self.image("FDSHAP.DAT", 9, range(0x60, 0x70), columns=4)
        self.assertEqual(made.size, (96, 96))
        for k in range(16):
            x, y = k % 4 * 24, k // 4 * 24
            self.assertEqual(shown(made.crop((x, y, x + 24, y + 24))), shown(self.image("FDSHAP.DAT", 9, 0x60 + k)))


    def test_frames_of_an_animation_keep_their_place_on_the_screen(self):
        """draw_x and draw_y open every anim_frame (src/include/anim.h)."""
        frames = [cut(FDOTHER[0x25], 8, FDOTHER[0x25][0])[k] for k in (0, 1)]
        places = [struct.unpack_from("<2h", f) for f in frames]
        self.assertEqual(places, [(18, 0), (0, 0)])
        self.assertEqual([struct.unpack_from("<2H", f, 9) for f in frames], [(17, 37), (59, 148)])
        made = self.image("FDOTHER.DAT", 0x25, (0, 1), columns=2)
        self.assertEqual(made.size, (59 + 4 + 59, 148))             # cells as large as the area the frames cover
        want = Image.new("RGBA", made.size)
        want.paste(self.image("FDOTHER.DAT", 0x25, 0), (18, 0))
        want.paste(self.image("FDOTHER.DAT", 0x25, 1), (63, 0))
        self.assertEqual(shown(made), shown(want))

    def test_frames_can_be_shown_over_another_picture_of_the_same_entry(self):
        """The ending draws the continent over the sky, picture 0 of entry 0x36."""
        made = self.image("FDOTHER.DAT", 0x36, (0x0A, 0x6D), columns=1, over=0)
        sky = self.image("FDOTHER.DAT", 0x36, 0)
        self.assertEqual(made.size, (320, 132 + 4 + 132))
        for top, k in ((0, 0x0A), (136, 0x6D)):
            want = sky.copy()
            want.alpha_composite(self.image("FDOTHER.DAT", 0x36, k), (116 - 0, 39 - 23))
            self.assertEqual(shown(made.crop((0, top, 320, top + 132))), shown(want))

    def test_a_group_without_columns_is_one_row(self):
        self.assertEqual(self.image("DATO.DAT", 0x4A, range(4)).size, (4 * 80 + 3 * 4, 80))

    def test_a_backdrop_fills_what_is_not_drawn_and_frames_the_pictures(self):
        """White pictures cannot be seen on a white page. Colour 8 of the base palette is a dark grey."""
        grey = (*vga(0)[8], 255)
        light = self.image("FDOTHER.DAT", 0x06, 0x7D)
        want = Image.new("RGBA", (4 + 3 + 4, 4 + 13 + 4), grey)
        want.alpha_composite(light, (4, 4))
        self.assertEqual(shown(self.image("FDOTHER.DAT", 0x06, 0x7D, backdrop=8)), shown(want))
        made = self.image("FDOTHER.DAT", 0x25, (0, 1), backdrop=8)
        want = Image.new("RGBA", (4 + 59 + 4 + 59 + 4, 4 + 148 + 4), grey)
        want.alpha_composite(self.image("FDOTHER.DAT", 0x25, 0), (4 + 18, 4))
        want.alpha_composite(self.image("FDOTHER.DAT", 0x25, 1), (4 + 63, 4))
        self.assertEqual(shown(made), shown(want))
        with self.assertRaises(convert.CannotConvert):
            convert.convert("FDOTHER.DAT", 0x33, 0, backdrop=8)
        with self.assertRaises(convert.CannotConvert):
            convert.convert("BG.DAT", 0, backdrop=256)


class Sounds(unittest.TestCase):
    def test_every_sample_is_the_bytes_of_the_bank(self):
        """AIL_internal_init_sample_inner 0x41190: format 0 (8-bit mono, unsigned), rate 0x2B11."""
        count = 0
        for e in BANKS:
            for i, want in enumerate(fdother_items(e)):
                made = convert.convert("FDOTHER.DAT", e, i)
                self.assertEqual(made.suffix, ".wav")
                self.assertEqual(struct.unpack_from("<I", made.data, 4)[0], len(made.data) - 8)
                self.assertEqual(len(made.data) % 2, 0)
                with wave.open(io.BytesIO(made.data)) as w:
                    self.assertEqual(w.getparams()[:4], (1, 1, 11025, len(want)))
                    self.assertEqual(w.readframes(len(want)), want)
                count += 1
        self.assertTrue(count)


def vlq(b: bytes, at: int) -> tuple[int, int]:
    v = 0
    while True:
        v, at = v << 7 | b[at] & 0x7F, at + 1
        if b[at - 1] < 0x80:
            return v, at


def play(ev: bytes) -> list[tuple[int, bytes]]:
    """AIL_internal_sequence_timer_isr 0x42F20 for one sequence with loop count 1: what is done in each call."""
    done, call, delay, at = [], -1, 0, 0
    channel, note, left = [-1] * 32, [0] * 32, [0] * 32
    pedal = [0] * 16
    while True:
        call += 1
        for i in range(32):
            if channel[i] != -1:
                left[i] -= 1
                if left[i] <= 0:
                    done.append((call, bytes((0x80 | channel[i], note[i], 0))))
                    channel[i] = -1
        delay -= 1
        if delay > 0:
            continue
        while ev[at] >= 0x80:
            status = ev[at]
            if status == 0xFF:
                kind = ev[at + 1]
                n, at = vlq(ev, at + 2)
                data, at = ev[at:at + n], at + n
                if kind == 0x2F:                        # AIL_internal_stop_sequence_inner 0x44480
                    done += [(call, bytes((0x80 | channel[i], note[i], 0))) for i in range(32) if channel[i] != -1]
                    done += [(call, bytes((0xB0 | c, 0x40, 0))) for c in range(16) if pedal[c] >= 0x40]
                    return done + [(call, b"\xff\x2f")]
                done.append((call, bytes((0xFF, kind)) + data))
            elif status & 0xF0 == 0xC0:
                done.append((call, ev[at:at + 2]))
                at += 2
            else:
                assert status & 0xF0 in (0x90, 0xB0, 0xE0), hex(status)
                done.append((call, ev[at:at + 3]))
                if status & 0xF0 == 0xB0 and ev[at + 1] == 0x40:
                    pedal[status & 15] = ev[at + 2]
                if status & 0xF0 == 0x90:
                    i = channel.index(-1)
                    channel[i], note[i] = status & 15, ev[at + 1]
                    left[i], at = vlq(ev, at + 3)
                else:
                    at += 3
        delay, at = ev[at], at + 1


def read_midi(b: bytes) -> tuple[int, list[tuple[int, bytes]]]:
    """(ticks per quarter note, [(tick, event)]) of a standard MIDI file with one track."""
    assert b[:8] == b"MThd\0\0\0\6"
    kind, tracks, division = struct.unpack_from(">3H", b, 8)
    assert (kind, tracks, b[14:18]) == (0, 1, b"MTrk")
    end, at, tick, out = 22 + struct.unpack_from(">I", b, 18)[0], 22, 0, []
    assert end == len(b)
    while at < end:
        delta, at = vlq(b, at)
        tick += delta
        assert b[at] >= 0x80, "running status"
        if b[at] == 0xFF:
            kind = b[at + 1]
            n, at = vlq(b, at + 2)
            out.append((tick, bytes((0xFF, kind)) + b[at:at + n]))
            at += n
        else:
            n = 2 if b[at] & 0xF0 in (0xC0, 0xD0) else 3
            out.append((tick, b[at:at + n]))
            at += n
    return division, out


class Music(unittest.TestCase):
    def test_every_track_is_what_the_sequencer_plays(self):
        tracks = {i: b for i, b in enumerate(archive("FDMUS.DAT")) if len(b) > 3}
        self.assertTrue(tracks)
        for i, xmi in tracks.items():
            at = xmi.index(b"EVNT")
            size = struct.unpack_from(">I", xmi, at + 4)[0]
            want = [(t, b"\xff\x01XMIDI tempo: %d us per quarter note" % int.from_bytes(e[2:], "big") if e[:2] == b"\xff\x51"
                     else b"\xff\x01XMIDI port: %d" % e[2] if e[:2] == b"\xff\x21" else e)
                    for t, e in play(xmi[at + 8:at + 8 + size])]
            made = convert.convert("FDMUS.DAT", i)
            self.assertEqual(made.suffix, ".mid")
            division, got = read_midi(made.data)
            # one tick = one call of the sequencer = 1/120 s
            self.assertEqual(got[0], (0, b"\xff\x51" + (500000).to_bytes(3, "big")))
            self.assertEqual(division * 1_000_000, 120 * 500000)
            self.assertTrue(got[1:] == want, i)        # assertEqual takes minutes to show a difference

    def song(self, events: str) -> list[tuple[int, str]]:
        """A made-up song, for the rules no track of the game uses."""
        ev = bytes.fromhex(events)
        form = b"XMIDEVNT" + struct.pack(">I", len(ev)) + ev + b"\0" * (len(ev) % 2)
        _, got = read_midi(midi.from_xmidi(b"FORM" + struct.pack(">I", len(form)) + form))
        return [(t, e.hex(" ")) for t, e in got[1:]]

    def test_a_delay_of_0_takes_one_interval(self):
        """0x43049: the counter goes from 0 to -1 and the next events are read in the next interval."""
        self.assertEqual(self.song("903C4005 00 913C4005 0A FF2F00"),
                         [(0, "90 3c 40"), (1, "91 3c 40"), (5, "80 3c 00"), (6, "81 3c 00"), (11, "ff 2f")])

    def test_the_end_stops_notes_and_releases_pedals(self):
        self.assertEqual(self.song("B2407F B3403F 903C4020 0A FF2F00"),
                         [(0, "b2 40 7f"), (0, "b3 40 3f"), (0, "90 3c 40"),
                          (10, "80 3c 00"), (10, "b2 40 00"), (10, "ff 2f")])

    def test_events_the_sequencer_treats_specially_are_refused(self):
        for c in (0x06, *range(0x6C, 0x71), *range(0x73, 0x78)):
            with self.assertRaises(ValueError, msg=hex(c)):
                self.song(f"B0{c:02x}00 FF2F00")
        self.assertEqual(self.song("B07100 FF2F00"), [(0, "b0 71 00"), (0, "ff 2f")])
        for ev in ("F00100 FF2F00", "803C00 FF2F00", "D000 FF2F00", "903C4010" * 33 + "FF2F00", "903C4010"):
            with self.assertRaises(ValueError, msg=ev):
                self.song(ev)
        self.song("903C4010" * 32 + "FF2F00")

    def test_the_revive_jingle(self):
        """Track 17 by hand: 884 intervals (7.4 s), 56 notes."""
        _, got = read_midi(convert.convert("FDMUS.DAT", 17).data)
        self.assertEqual(got[-1], (884, b"\xff\x2f"))
        self.assertEqual(sum(e[0] & 0xF0 == 0x90 for _, e in got), 56)
        self.assertEqual(sum(e[0] & 0xF0 == 0x80 for _, e in got), 56)


class Refusals(unittest.TestCase):
    def test_what_is_not_a_picture_a_sample_or_a_track(self):
        for name, index in [("FDMUS.DAT", (0,)), ("FIGANI.DAT", (2, 0)), ("SAMPLE.BNK", ()), ("FDTXT.DAT", (0,)),
                            *(("FDOTHER.DAT", (e,)) for e in NOT_MEDIA), ("FDOTHER.DAT", (0x03, 0))]:
            with self.assertRaises(convert.CannotConvert, msg=(name, index)):
                convert.convert(name, *index)

    def test_wrong_numbers(self):
        for name, index in [("FDOTHER.DAT", (0x67,)), ("FDOTHER.DAT", (0x1E,)), ("FDOTHER.DAT", (0x1E, 32)),
                            ("FDOTHER.DAT", (0x61, 0)), ("FDOTHER.DAT", (-1,)), ("DATO.DAT", (0, 4)), ("BG.DAT", (0, 0)),
                            ("FDICON.B24", (140, 0)), ("FDICON.B24", (0, 12)), ("FDSHAP.DAT", (33, 0)),
                            ("FDMUS.DAT", (20,)), ("FLAME.ICO", (0,)), ("BG.DAT", ())]:
            with self.assertRaises(convert.CannotConvert, msg=(name, index)):
                convert.convert(name, *index)

    def test_a_palette_only_goes_with_a_game_picture(self):
        for name, index in [("FDMUS.DAT", (1,)), ("FDOTHER.DAT", (0x1F, 0)), ("FLAME.ICO", ())]:
            with self.assertRaises(convert.CannotConvert, msg=(name, index)):
                convert.convert(name, *index, palette=0)

    def test_only_pictures_with_the_same_colours_go_together(self):
        for name, index, how in [("FDOTHER.DAT", (0x33, (0, 1)), {}), ("FDMUS.DAT", ((1, 2),), {}),
                                 ("FDOTHER.DAT", ((0x61, 0x64),), {}),              # two palettes
                                 ("BG.DAT", ((),), {}), ("BG.DAT", ((1, 2),), {"columns": 0}),
                                 ("BG.DAT", (1,), {"columns": 2}),                   # one picture is no group
                                 ("DATO.DAT", ((1, 2), 0), {"over": 1})]:            # over which entry?
            with self.assertRaises(convert.CannotConvert, msg=(name, index, how)):
                convert.convert(name, *index, **how)

    def test_every_fdother_entry_has_a_place_in_these_tests(self):
        known = [*SINGLE, *SHEETS, *ANIM_SHEETS, *BANKS, *NOT_MEDIA, 0x01, 0x04, 0x60]
        self.assertEqual(sorted(known), list(range(len(FDOTHER))))


class CommandLine(unittest.TestCase):
    def run_tool(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(HERE / "convert.py"), *args], capture_output=True)

    def test_a_second_process_writes_the_same_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            for args in (("FDOTHER.DAT", "0x1e", "3"), ("fdmus.dat", "16"), ("FDOTHER.DAT", "0x33", "3")):
                files = [Path(tmp) / f"{args[0]}{i}" for i in (1, 2)]
                for f in files:
                    done = self.run_tool(*args, "--out", str(f))
                    self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(files[0].read_bytes(), files[1].read_bytes())
                self.assertEqual(files[0].read_bytes(), convert.convert(args[0], *(int(a, 0) for a in args[1:])).data)

    def test_ranges_and_lists_of_numbers_make_a_sheet(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "x.png"
            done = self.run_tool("FDSHAP.DAT", "0x0c", "0xC0,0xC2-0xC4,200", "--columns", "2", "--out", str(out))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(out.read_bytes(),
                             convert.convert("FDSHAP.DAT", 12, (0xC0, 0xC2, 0xC3, 0xC4, 200), columns=2).data)
            done = self.run_tool("FDOTHER.DAT", "0x36", "9,10", "--over", "0", "--backdrop", "8", "--out", str(out))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertEqual(out.read_bytes(), convert.convert("FDOTHER.DAT", 0x36, (9, 10), over=0, backdrop=8).data)

    def test_a_refusal_ends_with_1_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "x.mid"
            self.assertEqual(self.run_tool("FDMUS.DAT", "0", "--out", str(out)).returncode, 1)
            self.assertFalse(out.exists())
            done = self.run_tool("FDMUS.DAT", "17", "--out", tmp)       # a folder
            self.assertEqual((done.returncode, b"Traceback" in done.stderr), (1, False))

    def test_a_sheet_has_no_default_name(self):
        for args in (("BG.DAT", "1,2"), ("BG.DAT", "2-1", "--out", "x.png"), ("BG.DAT", "1-2-3", "--out", "x.png")):
            done = self.run_tool(*args)
            self.assertEqual((done.returncode, b"Traceback" in done.stderr), (2, False), done.stderr)


if __name__ == "__main__":
    unittest.main()

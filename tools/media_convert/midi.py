"""XMIDI to standard MIDI, as the AIL sequencer of FD2.LE plays it (rules.md, "音樂")."""
from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "decoders"))
from fdmus_xmi_extractor import parse_iff_chunks  # noqa: E402

DIVISION, TEMPO = 60, 500_000      # 60 ticks in 0.5 s: one tick is one sequencer interval, 1/120 s
NOTE_SLOTS = 32                    # sounding notes a sequence can hold (0x433F0)
NOTE_OFF, NOTE_ON, CONTROLLER, PROGRAM, BEND = 0x80, 0x90, 0xB0, 0xC0, 0xE0
META, TEXT, PORT, END, SET_TEMPO, TIME_SIGNATURE, KEY_SIGNATURE = 0xFF, 0x01, 0x21, 0x2F, 0x51, 0x58, 0x59
SUSTAIN = 0x40
# Controllers the sequencer acts on instead of only passing them on (0x42630), and 0x70, which it resets at
# the end (0x444F4); no track has one.
SEQUENCER_CONTROLLERS = {0x06, *range(0x6C, 0x71), *range(0x73, 0x78)}


def _number(data: bytes, at: int) -> tuple[int, int]:
    value = 0
    while True:
        value, at = value << 7 | data[at] & 0x7F, at + 1
        if data[at - 1] < 0x80:
            return value, at


def _as_number(value: int) -> bytes:
    out = [value & 0x7F]
    while value := value >> 7:
        out.append(value & 0x7F | 0x80)
    return bytes(reversed(out))


def _meta(kind: int, data: bytes) -> bytes:
    return bytes((META, kind)) + _as_number(len(data)) + data


def _events(xmi: bytes) -> bytes:
    chunks = [c for c in parse_iff_chunks(xmi) if c["id"] == "EVNT"]
    if len(chunks) != 1:
        raise ValueError(f"XMIDI 有 {len(chunks)} 個 EVNT，不是一首樂曲")
    at = chunks[0]["payload_start"]
    return xmi[at:at + chunks[0]["size"]]


class _Notes:
    """The table of sounding notes: a note takes the first free slot, notes end in slot order."""

    def __init__(self):
        self.slots: list[tuple[int, int, int] | None] = [None] * NOTE_SLOTS       # end, channel, key

    def start(self, end: int, channel: int, key: int) -> None:
        if None not in self.slots:
            raise ValueError("同時發聲的音超過 32 個，AIL 會停止播放")
        self.slots[self.slots.index(None)] = (end, channel, key)

    def ending(self, now: int) -> list[tuple[int, bytes]]:
        """(time, note off) of the notes that end up to now, and forget them."""
        due = sorted((n[0], i, n) for i, n in enumerate(self.slots) if n and n[0] <= now)
        for _, i, _ in due:
            self.slots[i] = None
        return [(end, bytes((NOTE_OFF | channel, key, 0))) for end, _, (_, channel, key) in due]

    def stop(self, now: int) -> list[tuple[int, bytes]]:
        return [(now, bytes((NOTE_OFF | n[1], n[2], 0))) for n in self.slots if n]


def _play(ev: bytes) -> list[tuple[int, bytes]]:
    """(interval, MIDI event) of one pass over the events."""
    out: list[tuple[int, bytes]] = []
    notes, pedals, now, at = _Notes(), [0] * 16, 0, 0
    while True:
        status = ev[at]
        if status < 0x80:                                       # a delay; 0 still takes one interval
            now, at = now + max(status, 1), at + 1
            out += notes.ending(now)
        elif status == META:
            kind = ev[at + 1]
            size, at = _number(ev, at + 2)
            data, at = ev[at:at + size], at + size
            if kind == END:
                out += notes.stop(now)
                out += [(now, bytes((CONTROLLER | c, SUSTAIN, 0))) for c, v in enumerate(pedals) if v >= 0x40]
                return out + [(now, _meta(END, b""))]
            if kind == SET_TEMPO:
                data, kind = b"XMIDI tempo: %d us per quarter note" % int.from_bytes(data, "big"), TEXT
            elif kind == PORT:
                data, kind = b"XMIDI port: %d" % data[0], TEXT
            elif kind not in (TIME_SIGNATURE, KEY_SIGNATURE):
                raise ValueError(f"沒有 meta 事件 {kind:#04x} 的規則")
            out.append((now, _meta(kind, data)))
        else:
            kind, channel = status & 0xF0, status & 0x0F
            if kind not in (NOTE_ON, CONTROLLER, PROGRAM, BEND) or \
                    kind == CONTROLLER and ev[at + 1] in SEQUENCER_CONTROLLERS:
                raise ValueError(f"沒有事件 {ev[at:at + 2].hex(' ')} 的規則")
            size = 2 if kind == PROGRAM else 3
            event, at = ev[at:at + size], at + size
            out.append((now, event))
            if kind == CONTROLLER and event[1] == SUSTAIN:
                pedals[channel] = event[2]
            if kind == NOTE_ON:
                length, at = _number(ev, at)
                notes.start(now + max(length, 1), channel, event[1])


def from_xmidi(xmi: bytes) -> bytes:
    """A format 0 MIDI file of one pass over an XMIDI file with one song."""
    try:
        events = _play(_events(xmi))
    except IndexError:
        raise ValueError("XMIDI 的事件沒有結尾") from None
    track, last = [b"\0" + _meta(SET_TEMPO, TEMPO.to_bytes(3, "big"))], 0
    for time, event in events:
        track.append(_as_number(time - last) + event)
        last = time
    body = b"".join(track)
    return (b"MThd" + struct.pack(">I3H", 6, 0, 1, DIVISION) + b"MTrk" + struct.pack(">I", len(body)) + body)

"""Bookkeeping shared by the rules: the items of one resource kind and who refers to each of them."""
from __future__ import annotations

from dataclasses import dataclass, field

ZERO = "零引用"
LIMITED = "玩家接觸不到"
DEAD = "只被走不到的程式引用"
UNSURE = "判斷不出來"
UNREAD = "內容沒有被使用"
EMPTY = "內容是空的"
EMPTY_USED = "有引用但內容是空的"


@dataclass
class Entry:
    label: str
    where: str                       # FILE+0x... or 0x... (Ghidra address)
    note: str = ""                   # facts that help the reader of a clue
    refs: list[str] = field(default_factory=list)
    dead: list[str] = field(default_factory=list)
    limited: list[str] = field(default_factory=list)     # reachable, but never for the player
    reason: str = ""                 # why this item has no reference, when it is not Kind.absence
    unsure: str = ""                 # what cannot be decided from the code and the data
    unread: str = ""                 # written or copied, but its content never matters: how
    empty: bool = False              # the slot holds nothing
    group: object = None             # clues with equal group and status are written as one, with this title
    title: str = ""
    n: int = 0                       # number of the item within its group

    @property
    def status(self) -> str | None:
        """None: used by something the game can reach."""
        if self.unsure:
            return UNSURE
        if self.unread:
            return UNREAD
        if self.refs:
            return EMPTY_USED if self.empty else None
        if self.limited:
            return LIMITED
        if self.empty:
            return EMPTY
        return DEAD if self.dead else ZERO


class Kind:
    """One resource kind: its items and the references found for each."""

    def __init__(self, survey, name: str, data: str, absence: str):
        self.survey, self.name, self.data = survey, name, data
        self.absence = absence       # what was searched, so why "no reference" means unused
        self.entries: dict[object, Entry] = {}
        self.silent = False          # empty slots are the format's end marks: counted, not reported

    def add(self, key, label: str, where: str, **kw) -> Entry:
        if key in self.entries:
            raise ValueError(f"{self.name}：項目 {key} 重複")
        self.entries[key] = Entry(label, where, n=key[-1] if isinstance(key, tuple) else key, **kw)
        return self.entries[key]

    def use(self, keys, why: str, live: bool = True) -> None:
        """A reference at a place the caller names in `why`: game data, a table or a call argument."""
        for k in keys:
            if k not in self.entries:
                raise KeyError(f"{self.name}：{why} 指到不存在的項目 {k}")
            (self.entries[k].refs if live else self.entries[k].dead).append(why)

    def limit(self, keys, why: str) -> None:
        """A use the player never meets: only computer-controlled units have the item or cast the spell."""
        for k in keys:
            self.entries[k].limited.append(why)

    def rule(self, keys, func: str, pattern: str, why: str) -> None:
        """A reference made by an instruction; `pattern` must still match in func."""
        at = self.survey.p.find(func, pattern)
        self.use(keys, f"{why}（{func} {at:#x}）", live=func in self.survey.reach)

    def unsure(self, keys, why: str) -> None:
        for k in keys:
            self.entries[k].unsure = why

    @property
    def clues(self) -> list[tuple[object, Entry]]:
        return [(k, e) for k, e in self.entries.items() if e.status and not (self.silent and e.status == EMPTY)]

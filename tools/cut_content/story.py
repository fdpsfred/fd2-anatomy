"""What each map's chapter really does: which event handlers can run, which spawn groups are placed,
which chapter text pages belong to which map. All rules here are explained in reference_rules.md.
"""
from __future__ import annotations

import re
from functools import cached_property, lru_cache

from game_data import GameData
from program import Program

NEVER_TURN = NO_HANDLER = NO_PICKUP = 0xFF
GROUP_AT_LOAD = 0
TABLES = ("data_fd2_chapter_init_handler_table", "data_fd2_chapter_end_handler_table",
          "data_fd2_chapter_post_action_handler_table")
HANDLERS = "data_fd2_chapter_event_handler_table"
LOADERS = ("fd2_init_battle_state_for_chapter", "fd2_load_chapter_battle_data")
CHAPTER_ID = "[data_fd2_chapter_current_chapter_id]"
PLACERS = {"fd2_place_spawn_group_and_dump_tmp": 0, "fd2_animate_party_addition_with_appear_effect": 0,
           "fd2_cinematic_place_spawn_group_with_white_flash": 2}
# A group number that is computed: handler, instruction that shows how, groups for the turns it runs on.
# None as the turn list means the handler counts by itself.
COMPUTED_GROUPS = {
    "fd2_chapter_event_handler_1b__ch8_reinforcement": (r"push .*battle_turn_counter", lambda t: {t}),
    "fd2_chapter_event_handler_36__ch24_reinforcement": (r"push .*battle_turn_counter", lambda t: {t}),
    "fd2_chapter_event_handler_39__ch26_reinforcement": (r"push .*battle_turn_counter", lambda t: {t}),
    "fd2_chapter_event_handler_2f__ch21_reinforcement": (r"sar eax, 1", lambda t: {t // 2}),
    "fd2_chapter_event_handler_31__ch22_reinforcement": (r"sar eax, 1", lambda t: {t // 2}),
    "fd2_chapter_event_handler_34__ch23_spawn_cutscene":
        (r"sub al, 0xe", lambda t: {(t - 0x0E) * 2 & 0xFF, ((t - 0x0E) * 2 & 0xFF) + 1}),
}
# Counters kept in chapter_event_state: handler, function and instruction that set the first value,
# instruction that ends the count, groups.
COUNTED_GROUPS = {
    "fd2_chapter_event_handler_1f__ch9_reinforcement":
        ("fd2_chapter_event_handler_1e__ch9_laiten_defeat", r"mov byte ptr \[eax \+ 0x10\], 2", None, {2, 3}),
    "fd2_chapter_event_handler_4a__ch29_spawn_cutscene":
        ("fd2_chapter_event_handler_4b__ch29_yuni_endgame_trigger", r"mov byte ptr \[eax \+ 0x10\], 4",
         r"cmp .*, 7$", {4, 5, 6, 7}),
    "fd2_chapter_event_handler_52__ch30_fiend_warp":
        ("fd2_chapter_event_handler_51__ch30_boss_defeat_pump", r"inc byte ptr \[eax \+ 0x10\]",
         r"cmp .*, 4$", {1, 2, 3}),
}
WRAPPERS = {"fd2_animate_party_addition_with_appear_effect", "fd2_cinematic_place_spawn_group_with_white_flash"}


class Story:
    def __init__(self, prog: Program, data: GameData):
        self.p, self.d = prog, data
        self.chapters = len(prog.table(TABLES[0], "<I"))
        self.handler_names = [prog.symbol(a) for a in prog.table(HANDLERS, "<I")]
        self._memo: dict[int, tuple[dict, dict]] = {}

    # ------------------------------------------------------------ which map a function works on
    @cached_property
    def _roots(self) -> list[set[str]]:
        rows = [self.p.table(t, "<I") for t in TABLES]
        return [{self.p.symbol(r[c]) for r in rows} for c in range(self.chapters)]

    @lru_cache(maxsize=None)
    def _closure(self, func: str) -> frozenset[str]:
        return self.p.closure((func,))

    @cached_property
    def loaded_maps(self) -> dict[str, list[tuple[int, int]]]:
        """For a function that loads a map of its own: (address from which it holds, map)."""
        out: dict[str, list[tuple[int, int]]] = {}
        tables = {f for r in self._roots for f in r}
        own = {f: c for c, r in enumerate(self._roots) for f in r}
        for f, rows in self.p.code.items():
            cur, pushed = own.get(f), None
            for i in rows:
                if CHAPTER_ID in i.text and i.op == "mov" and i.text.startswith("mov dword ptr"):
                    cur = int(i.args.split(", ")[1], 0) if re.search(r", (0x)?[0-9a-f]+$", i.args) else None
                elif CHAPTER_ID in i.text and i.op == "inc" and cur is not None:
                    cur += 1
                elif i.op == "push":
                    pushed = i
                elif i.op == "call" and i.text.split()[-1] in LOADERS:
                    at = cur
                    if pushed and re.fullmatch(r"(0x)?[0-9a-f]+", pushed.args) and i.text.endswith(LOADERS[1]):
                        at = int(pushed.args, 0)
                    if at is not None and (f in tables or i.text.endswith(LOADERS[1])):
                        out.setdefault(f, []).append((i.addr, at))
        return out

    def map_after_load(self, func: str, addr: int) -> int | None:
        held = [m for a, m in self.loaded_maps.get(func, ()) if a <= addr]
        return held[-1] if held else None

    def functions(self, chapter: int) -> set[str]:
        """Functions that run for the chapter, live event handlers included."""
        out: set[str] = set()
        if chapter < self.chapters:
            for f in self._roots[chapter] | {self.handler_names[h] for h in self.handlers(chapter)}:
                out |= self._closure(f)
        return out

    def maps_of(self, addr: int) -> set[int]:
        """Maps whose data is loaded when the instruction at addr runs."""
        out: set[int] = set()
        seen: set[tuple[str, int]] = set()
        todo = [(f, addr) for f in self.p.entries_reaching(addr)]
        while todo:
            f, at = todo.pop()
            if (f, at) in seen:
                continue
            seen.add((f, at))
            held = self.map_after_load(f, at)
            if held is not None:
                out.add(held)
                continue
            out |= self._own_chapters.get(f, set())
            if f not in self._own_chapters:
                for caller, site in self.p.calls.get(f, ()):
                    todo += [(g, site) for g in self.p.entries_reaching(site)]
        return out

    @cached_property
    def _own_chapters(self) -> dict[str, set[int]]:
        """Function run by a dispatch table -> chapters it runs in."""
        out: dict[str, set[int]] = {n: set() for n in self.handler_names}
        for c in range(self.chapters):
            for f in self._roots[c] | {self.handler_names[h] for h in self.handlers(c)}:
                out.setdefault(f, set()).add(c)
        return out

    # ------------------------------------------------------------ groups and handlers
    def placed_spawns(self, chapter: int) -> list:
        """Spawn records that are put on the map."""
        s, groups = self.d.setup(chapter), self.groups(chapter)
        return [r for r in s.spawns[:s.spawn_count] if r.group in groups]

    def units_in_order(self, chapter: int) -> list:
        """The spawn records of a story map by unit slot: slots follow the order the records are put down."""
        s, groups = self.d.setup(chapter), list(self.groups(chapter))
        if s.party_slots:
            raise ValueError(f"地圖 {chapter} 前面的單位是隊員，不能由出場紀錄決定單位序號")
        return sorted(self.placed_spawns(chapter), key=lambda r: (groups.index(r.group), r.index))

    def turn_fires(self, chapter: int, slot: int) -> bool:
        turn, h, _ = self.d.setup(chapter).turn_events[slot]
        written = {i for g in self.handlers(chapter) for i in self._turn_writers.get(g, ())}
        return chapter < self.chapters and h != NO_HANDLER and (turn != NEVER_TURN or slot in written)

    def groups(self, chapter: int) -> dict[int, list[str]]:
        """Spawn groups placed on the map -> where."""
        return self._solve(chapter)[0]

    def handlers(self, chapter: int) -> dict[int, list[str]]:
        """Event handlers that can run on the map -> what triggers them."""
        return self._solve(chapter)[1]

    @cached_property
    def _group_sites(self):
        """(groups or callable, functions whose entry leads there, push address)."""
        out = []
        for callee, k in PLACERS.items():
            for a in self.p.call_args(callee, k):
                if a.func in WRAPPERS or a.func == LOADERS[1]:
                    continue
                entries = frozenset(self.p.entries_reaching(a.push))
                if a.value is not None:
                    out.append((lambda _t, v=a.value: {v}, entries, a.push))
                elif a.func in COMPUTED_GROUPS:
                    pattern, rule = COMPUTED_GROUPS[a.func]
                    self.p.find(a.func, pattern)
                    out.append((lambda turns, r=rule: set().union(*map(r, turns)) if turns else set(),
                                entries, a.push))
                elif a.func in COUNTED_GROUPS:
                    setter, first, last, groups = COUNTED_GROUPS[a.func]
                    self.p.find(setter, first)
                    if last:
                        self.p.find(a.func, last)
                    out.append((lambda _t, g=groups: g, entries, a.push))
                else:
                    raise LookupError(f"{a.func} {a.call:#x}：出場組是算出來的，沒有規則")
        return out

    @cached_property
    def _turn_writers(self) -> dict[int, set[int]]:
        """Handler -> turn-event slots whose turn it rewrites (chapter_battle_setup +3 + 3*slot)."""
        users = self.p.users("data_fd2_chapter_battle_setup_ptr")
        out: dict[int, set[int]] = {}
        for h, n in enumerate(self.handler_names):
            if n in users:
                for i in self.p.code[n]:
                    m = re.fullmatch(r"mov byte ptr \[e..(?: \+ ([369]))\], [abcd]l", i.text)
                    if m:
                        out.setdefault(h, set()).add((int(m[1]) - 3) // 3)
        return out

    @lru_cache(maxsize=None)
    def tile_events(self, chapter: int) -> tuple[dict[int, int], dict[int, int]]:
        """(step events, pickups) that have a tile: index -> file offset of the first such tile."""
        tile_set = self.d.setup(chapter).tile_set
        attrs = self.d.tile_attributes(tile_set)
        steps: dict[int, int] = {}
        pickups: dict[int, int] = {}
        for word, flags, _, at in self.d.tile_map(chapter)[2]:
            event = flags & 0x1F
            if attrs[word & 0x3FF][0] & 0x60:
                pickups.setdefault(event, at)
            elif event:
                steps.setdefault(event - 1, at)
        return steps, pickups

    @lru_cache(maxsize=None)
    def walkable_pickups(self, chapter: int) -> frozenset[int]:
        """Pickups with a tile a unit can walk on; the others only change the picture of their tile."""
        attrs = self.d.tile_attributes(self.d.setup(chapter).tile_set)
        cells = [(attrs[word & 0x3FF], flags) for word, flags, _, _ in self.d.tile_map(chapter)[2]]
        return frozenset(flags & 0x1F for (kind, terrain, _, _), flags in cells
                         if kind & 0x60 and terrain not in self.walls)

    @cached_property
    def walls(self) -> set[int]:
        """Terrain classes that cost every job but JOB_NONE the highest cost of the table."""
        rows = self.p.table("data_fd2_battle_movement_cost_table", "<20B")
        none, highest = self.p.enum("job_id")["JOB_NONE"], max(map(max, rows))
        return {t for t in range(20) if all(r[t] == highest for j, r in enumerate(rows) if j != none)}

    def _solve(self, chapter: int):
        if chapter in self._memo:
            return self._memo[chapter]
        s = self.d.setup(chapter)
        battle = chapter < self.chapters
        steps, pickups = self.tile_events(chapter)
        groups: dict[int, list[str]] = {GROUP_AT_LOAD: ["載入地圖時放置"]}
        live: dict[int, list[str]] = {}

        def add(h: int, why: str) -> bool:
            if h >= len(self.handler_names):
                raise ValueError(f"地圖 {chapter} 的事件編號 {h:#x} 超出派遣表")
            if why in live.setdefault(h, []):
                return False
            live[h].append(why)
            return True

        if battle:
            for i, (h, trigger) in enumerate(s.step_events):
                if h != NO_HANDLER and i in steps:
                    add(h, f"踩踏事件 {i}")
            for i, (kind, param) in enumerate(s.pickups):
                if i in pickups and kind not in (0, 1, NO_PICKUP):
                    add(param, f"寶箱或埋藏物 {i}")
        changed = True
        while changed:
            changed = False
            if battle:
                rewritten = {slot for h in live for slot in self._turn_writers.get(h, ())}
                for i, (turn, h, _phase) in enumerate(s.turn_events):
                    if h != NO_HANDLER and (turn != NEVER_TURN or i in rewritten):
                        changed |= add(h, f"回合事件 {i}（第 {turn} 回合）" if turn != NEVER_TURN
                                       else f"回合事件 {i}（回合由事件改寫）")
                for r in s.spawns[:s.spawn_count]:
                    if r.group in groups and r.drop[0] == 2:
                        changed |= add(r.drop[1], f"擊倒出場紀錄 {r.index}")
            funcs = set()
            for f in (self._roots[chapter] if battle else set()) | {self.handler_names[h] for h in live}:
                funcs |= self._closure(f)
            for rule, entries, push in self._group_sites:
                own = {self.map_after_load(f, push) for f in entries} - {None}
                if (chapter not in own) if own else not (entries & funcs):
                    continue
                turns = [t for t, h, _ in s.turn_events
                         if h in live and t != NEVER_TURN and self.handler_names[h] in entries]
                for g in rule(turns):
                    if g not in groups:
                        groups[g] = [f"{self.p.func_at(push)} {push:#x}"]
                        changed = True
        self._memo[chapter] = groups, live
        return groups, live

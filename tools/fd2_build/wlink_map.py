"""The symbol lines of a wlink map: the one reader of every tool that takes names from a map.

A symbol line is  SSSS:OOOOOOOO<flag> <symbol>  with flag ' ' (public), '*' (unreferenced),
'+' (only referenced locally) or 's' (static, listed under `option statics`). The symbol is written
in one of two ways:

  C way    a single word, the linker name:                 0001:0000159a  fd2_load_resource
  C++ way  the declaration wlink prints for a symbol with a C++ name (a symbol the C++ compiler
           WPP386 defined outside extern "C"):
             0002:0000769cs char unsigned near * near g_ani_cursor
             0002:0000346ds char unsigned const near cutscene_event_script_data[]
             0001:00001679  void near fd2_play_figani_char_intro_animation( long unsigned )
             0002:00000808  void (near * const near data_fd2_chapter_event_handler_table[])( long unsigned )
           The identifier is the word before the array brackets or before the parameter list;
           in a pointer to function it is the word inside the first parentheses.

The build declares every public symbol inside extern "C" (rebuild_info/src_conventions.md), so in
a map of the build only static symbols may be written the C++ way; cxx_public_problems() is the
build's check of that.

code_object_data_problems() is the build's other check: in the code object (segment 1), every
symbol of a module the build compiled from src/ is a function. WPP386 in the flat memory model
puts a const object that is not an array (a scalar, a double, a structure) into the code segment
(rebuild_info/original_compiler.md); the original has no such data, so src/ must not define any.

This file is in tools/fd2_build/ because the build itself runs the check, and tools/shared_cache/
exports this directory with a commit to rebuild it.
"""
from __future__ import annotations

import re
from typing import Iterator, NamedTuple, Optional

FLAGS = " +*s"
STATIC = "s"
ADDRESS = re.compile(r"^([0-9a-fA-F]{4}):([0-9a-fA-F]{8})")
MODULE = re.compile(r"^Module:\s+(.+?)\s*$")
_IDENT = r"[A-Za-z_]\w*"
# C++ way, data: type words (no brackets or parentheses), the identifier, array brackets
_CXX_DATA = re.compile(r"^[^()\[\]]*?\s(%s)(?:\[\d*\])*$" % _IDENT)
# C++ way, function: return type words, the identifier, one parameter list
_CXX_FUNCTION = re.compile(r"^(?:[^()\[\]]*?\s)?(%s)\([^()]*\)$" % _IDENT)
# C++ way, pointer to function: return type words, (pointer words, the identifier, array
# brackets), one parameter list
_CXX_FUNCTION_POINTER = re.compile(r"^[^()\[\]]*\([^()\[\]]*\*[^()\[\]]*?\s(%s)(?:\[\d*\])*\)\([^()]*\)$"
                                   % _IDENT)


class MapError(ValueError):
    """A line that starts with segment:offset and is not a symbol line this reader knows."""


class Symbol(NamedTuple):
    seg: int        # the map's segment number = the LE object number; 0 = absolute
    off: int
    flag: str       # one of FLAGS
    name: str       # the identifier
    cxx: bool       # written the C++ way
    text: str       # the symbol as the map writes it

    @property
    def static(self) -> bool:
        return self.flag == STATIC


def identifier(text: str) -> Optional[str]:
    """The identifier in a symbol as wlink writes it, in its map and in its messages; None for
    an unknown way of writing."""
    if not re.search(r"\s", text):
        return text
    if text.endswith(")"):
        m = _CXX_FUNCTION.match(text) or _CXX_FUNCTION_POINTER.match(text)
    else:
        m = _CXX_DATA.match(text)
    return m.group(1) if m else None


def parse_line(line: str) -> Optional[Symbol]:
    """The symbol of one map line; None for a line that does not start with segment:offset.
    MapError for a segment:offset line of an unknown flag or an unknown way of writing."""
    m = ADDRESS.match(line)
    if not m:
        return None
    rest = line[m.end():].rstrip()
    flag, text = rest[:1], rest[1:].strip()
    if flag not in FLAGS or not flag or not text:
        raise MapError("unknown symbol line %r" % line)
    seg, off = int(m.group(1), 16), int(m.group(2), 16)
    name = identifier(text)
    if name is None:
        raise MapError("unknown symbol line %r" % line)
    return Symbol(seg, off, flag, name, bool(re.search(r"\s", text)), text)


def symbols(map_text: str) -> Iterator[tuple]:
    """(Symbol, the text of the Module line it stands under or None) for every symbol line."""
    module = None
    for line in map_text.splitlines():
        mm = MODULE.match(line)
        if mm:
            module = mm.group(1)
            continue
        s = parse_line(line)
        if s is not None:
            yield s, module


def module_source(module: str) -> str:
    """The source file of a Module line's text, with forward slashes: the path in parentheses of
    `E:\\out\\obj\\anidec.obj(C:\\anim\\anidec.c)`; a text without parentheses as it is."""
    m = re.match(r".*\((.*)\)$", module)
    return m.group(1).replace("\\", "/") if m else module


def cxx_public_problems(map_text: str) -> list:
    """One message per symbol that is written the C++ way and is not static: a public symbol
    the C++ compiler named itself, because no header declares it inside extern "C"."""
    return ["%s (%s) has a C++ name in the map: %04x:%08x %s -- declare it in a header between "
            "FD2_EXTERN_C_BEGIN and FD2_EXTERN_C_END (src/include/fd2.h), or make it static"
            % (s.name, module or "no module", s.seg, s.off, s.text)
            for s, module in symbols(map_text) if s.cxx and not s.static]


# a function of a module compiled from src/, by the project's naming rule (CLAUDE.md)
_GAME_FUNCTION = re.compile(r"^(?:fd2_\w+|main|crt_equivalent_\w+)$")


def code_object_data_problems(map_text: str, vendor=()) -> list:
    """One message per symbol of the code object (segment 1) that is not a function, among the
    modules compiled from a .c file of src/: the builds mount src/ as C: and name its files by
    their path on C: or relative to it, so a .c on another drive (the replay harness) is not one.
    A symbol written the C++ way is a function when its text is
    a function declaration; one written the C way when its name is that of a game function
    (fd2_*, main, crt_equivalent_*). vendor: source paths under src/ with forward slashes, the
    vendor modules whose names follow the vendor's rule (build_fd2.FILE_CC); they are skipped,
    as are library modules, objects without a .c source and symbols above the first Module line."""
    skip = {v.lower() for v in vendor}
    bad = []
    for s, module in symbols(map_text):
        if s.seg != 1 or module is None:
            continue
        m = re.match(r"^(?:([A-Za-z]):/)?(.+\.c)$", module_source(module), re.I)
        if not m or (m.group(1) or "C").upper() != "C" or m.group(2).lower() in skip:
            continue
        function = _CXX_FUNCTION.match(s.text) is not None if s.cxx else _GAME_FUNCTION.match(s.name) is not None
        if not function:
            bad.append("%s (%s) is in the code object and is not a function: %04x:%08x %s -- a const "
                       "object that is not an array goes to the code segment; write it the way the "
                       "original did (rebuild_info/src_conventions.md)"
                       % (s.name, module, s.seg, s.off, s.text))
    return bad

// PROTOTYPE (src-ghidra-refine 05): function-level emulation of one function of the
// CURRENT program (original FD2.LE or the rebuild) starting from a DOSBox-X snapshot.
//
// Runs in the snapshot's runtime address space: the whole guest RAM (proto_snapmap.py
// <prefix>.ram) is loaded into the emulator; the function entry and every symbol are
// looked up BY NAME in the current program and moved to runtime addresses with the
// layout's per-object runtime bases.  Inputs are symbolic, so one spec drives both programs:
//   args    comma list of cdecl args, each HEX or LO-HI (every combination is run), or '-'
//   patch   ';' list of SYM+OFF=HEX (static global) or *SYM+OFF=HEX (heap block a pointer
//           global points to), applied before every run, or '-'
//   seeds   'A-B': run once per value of data_fd2_shared_rng_seed in [A,B], or '-'
//   owners  ';' list of data_fd2_* pointer globals that the JUDGE decided (by type, from the
//           asm that allocates / frees the block) own the heap block their value points at, or '-'
//   ptrs    ';' list of NAME+OFF (static global or *OWNER) that the JUDGE decided hold a
//           32-bit pointer, or '-'
// The script never decides ownership or pointer-ness itself: it only prints the globals whose
// value equals a used heap block's data pointer as candidates (evidence for the judge).
// Run key = "arg,arg,...,seed".
//
// Per run, a memory-access filter records
//   OUT     every byte written (final value, even when equal to the initial value)
//   IN      live-in bytes: read before any write in this run (the run's real inputs)
// Each byte is named:
//   game    SYM+off for data_fd2_* globals (the containing defined data wins over inner
//           labels), *OWNER+off inside the heap block of a judged owner (block extent from
//           the Watcom near-heap header word at ptr-4)
//   other   any other static (CRT / AIL / unnamed), heap not owned by a judged owner, the rest
//   skipped stack (between the CRT stack-limit globals), code object (instruction bytes)
//   argbuf  beyond guest RAM: test-supplied buffers (pass e.g. 1000000 as an output pointer)
// Only the judged pointer fields (ptrs) are rewritten as &NAME+off when their value points
// into an object or a judged owner's block, so pointer values compare across programs; every
// other byte is left raw.
// Output TSV per run: key, status, eax, steps, OUT(game), IN(game), counts, OUT(other)
// After each run every written byte is restored from the RAM image (runs are independent).
// args: <prefix> <function> <out.tsv> <maxSteps> <args> <patch> <seeds> <owners> <ptrs>
import ghidra.app.script.GhidraScript;
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.emulator.MemoryAccessFilter;
import ghidra.pcode.emulate.BreakCallBack;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.listing.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

public class ProtoEmuDiff extends GhidraScript {
  long[][] objs;            // {static_base, size, runtime_base}
  byte[] ram;
  AddressSpace sp;
  SymbolTable st;
  Listing listing;
  long stackLow, stackTop;
  TreeMap<Long, long[]> owned = new TreeMap<>();     // block data ptr -> {end}
  Map<Long, String> ownerName = new HashMap<>();
  Map<Long, String[]> nameCache = new HashMap<>();
  Set<String> ptrFields = new HashSet<>();           // "NAME:off(hex)" judged to hold a pointer

  long rt(long a) {
    for (long[] o : objs) if (a >= o[0] && a < o[0] + o[1]) return o[2] + (a - o[0]);
    throw new RuntimeException("not in an object: " + Long.toHexString(a));
  }
  int objOf(long lin) {
    for (int i = 0; i < objs.length; i++) if (lin >= objs[i][2] && lin < objs[i][2] + objs[i][1]) return i;
    return -1;
  }
  long sym(String names) {   // "A|B": first alias that exists (CRT names differ between the two programs)
    for (String name : names.split("[|]")) for (String n : new String[]{name, "_" + name}) {
      List<Symbol> l = st.getGlobalSymbols(n);
      if (!l.isEmpty()) return l.get(0).getAddress().getOffset();
    }
    throw new RuntimeException("symbol not found: " + names);
  }
  // end (exclusive) of the used Watcom near-heap block whose data pointer is v, or -1
  long usedBlockEnd(long v) {
    if (v < 0x1000 || v + 4 >= ram.length || objOf(v) >= 0) return -1;
    long h = rd32(v - 4);
    if ((h & 1) == 0 || (h & ~1L) < 8 || v - 4 + (h & ~1L) > ram.length) return -1;
    return v - 4 + (h & ~1L);
  }
  long rd32(long lin) {
    return (ram[(int) lin] & 0xffL) | (ram[(int) lin + 1] & 0xffL) << 8 | (ram[(int) lin + 2] & 0xffL) << 16 | (ram[(int) lin + 3] & 0xffL) << 24;
  }
  // static address -> {symbol, offset}: containing defined data first, else nearest label
  String[] nameStatic(long a) {
    Address ad = sp.getAddress(a);
    Data d = listing.getDataContaining(ad);
    if (d != null && d.getPrimarySymbol() != null && !d.getPrimarySymbol().getName().startsWith("DAT_"))
      return new String[]{d.getPrimarySymbol().getName(), Long.toHexString(a - d.getAddress().getOffset())};
    for (long k = 0; k < 0x2000; k++) {
      Symbol s = st.getPrimarySymbol(sp.getAddress(a - k));
      if (s != null) return new String[]{s.getName(), Long.toHexString(k)};
    }
    return new String[]{"static:" + Long.toHexString(a), "0"};
  }
  // linear address -> {class, name, offset}; class = game | other | skip
  String[] classify(long lin) {
    if (lin >= stackLow && lin < stackTop) return new String[]{"skip", "stack", "0"};
    // beyond guest RAM: only test-supplied buffers live there (e.g. an output-pointer arg)
    if (lin >= ram.length) return new String[]{"game", "argbuf", Long.toHexString(lin - ram.length)};
    int o = objOf(lin);
    if (o == 0) return new String[]{"skip", "code", "0"};
    if (o > 0) {
      long s = objs[o][0] + (lin - objs[o][2]);
      String[] n = nameCache.computeIfAbsent(s, this::nameStatic);
      return new String[]{n[0].startsWith("data_fd2_") ? "game" : "other", n[0], n[1]};
    }
    Map.Entry<Long, long[]> e = owned.floorEntry(lin);
    if (e != null && lin < e.getValue()[0])
      return new String[]{"game", "*" + ownerName.get(e.getKey()), Long.toHexString(lin - e.getKey())};
    return new String[]{"other", "lin:" + Long.toHexString(lin), "0"};
  }
  String pointerToken(long v) {
    if (v == 0) return null;
    int o = objOf(v);
    if (o > 0) { String[] n = nameStatic(objs[o][0] + (v - objs[o][2])); return "&" + n[0] + "+" + n[1]; }
    if (o == 0) { Function f = getFunctionContaining(sp.getAddress(objs[0][0] + (v - objs[0][2])));
      return f == null ? null : "&" + f.getName() + "+" + Long.toHexString(objs[0][0] + (v - objs[0][2]) - f.getEntryPoint().getOffset()); }
    Map.Entry<Long, long[]> e = owned.floorEntry(v);
    if (e != null && v <= e.getValue()[0]) return "&*" + ownerName.get(e.getKey()) + "+" + Long.toHexString(v - e.getKey());
    return null;
  }
  // render {lin -> byte} of one class into "NAME:off=val,..." groups with pointer tokens
  String render(Map<Long, Byte> bytes, String cls) {
    TreeMap<String, TreeMap<Long, Byte>> g = new TreeMap<>();
    for (Map.Entry<Long, Byte> e : bytes.entrySet()) {
      String[] c = classify(e.getKey());
      if (!c[0].equals(cls)) continue;
      g.computeIfAbsent(c[1], k -> new TreeMap<>()).put(Long.parseLong(c[2], 16), e.getValue());
    }
    StringBuilder sb = new StringBuilder();
    for (Map.Entry<String, TreeMap<Long, Byte>> e : g.entrySet()) {
      TreeMap<Long, Byte> m = e.getValue();
      StringBuilder v = new StringBuilder();
      for (Iterator<Long> it = m.keySet().iterator(); it.hasNext(); ) {
        long off = it.next();
        // only fields the judge listed as pointers are rewritten (no value-based guessing)
        if (ptrFields.contains(e.getKey() + ":" + Long.toHexString(off)) && m.containsKey(off + 1) && m.containsKey(off + 2) && m.containsKey(off + 3)) {
          long val = (m.get(off) & 0xffL) | (m.get(off + 1) & 0xffL) << 8 | (m.get(off + 2) & 0xffL) << 16 | (m.get(off + 3) & 0xffL) << 24;
          String t = pointerToken(val);
          if (t != null) { v.append(Long.toHexString(off)).append('=').append(t).append(','); it.next(); it.next(); it.next(); continue; }
        }
        v.append(Long.toHexString(off)).append('=').append(String.format("%02X", m.get(off) & 0xff)).append(',');
      }
      sb.append(e.getKey()).append(':').append(v).append(' ');
    }
    return sb.toString().trim();
  }
  byte[] hex(String h) {
    byte[] b = new byte[h.length() / 2];
    for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(h.substring(2 * i, 2 * i + 2), 16);
    return b;
  }

  // per-run access recorder
  boolean recording = false;
  TreeMap<Long, Byte> written = new TreeMap<>(), liveIn = new TreeMap<>();
  class Recorder extends MemoryAccessFilter {
    protected void processRead(AddressSpace spc, long off, int size, byte[] values) {
      if (!recording || !spc.equals(sp)) return;
      for (int i = 0; i < size; i++) { long x = off + i; if (!written.containsKey(x) && !liveIn.containsKey(x)) liveIn.put(x, values[i]); }
    }
    protected void processWrite(AddressSpace spc, long off, int size, byte[] values) {
      if (!recording || !spc.equals(sp)) return;
      for (int i = 0; i < size; i++) written.put(off + i, values[i]);
    }
  }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    String prefix = a[0], fn = a[1], out = a[2];
    int maxSteps = Integer.parseInt(a[3]);
    String argSpec = a[4], patchSpec = a[5], seedSpec = a[6], ownerSpec = a[7], ptrSpec = a[8];
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    st = currentProgram.getSymbolTable();
    listing = currentProgram.getListing();
    String js = new String(Files.readAllBytes(Paths.get(prefix + ".layout.json")));
    Matcher om = Pattern.compile("\"static_base\":\\s*(\\d+),\\s*\"size\":\\s*(\\d+),\\s*\"runtime_base\":\\s*(\\d+)").matcher(js);
    List<long[]> ol = new ArrayList<>();
    while (om.find()) ol.add(new long[]{Long.parseLong(om.group(1)), Long.parseLong(om.group(2)), Long.parseLong(om.group(3))});
    objs = ol.toArray(new long[0][]);
    ram = Files.readAllBytes(Paths.get(prefix + ".ram"));

    long entry = rt(sym(fn));
    stackLow = rd32(rt(sym("_STACKLOW|data_crt_stk_check_stack_limit")));
    stackTop = rd32(rt(sym("_STACKTOP|data_crt_bootstrap_esp_at_entry")));
    long esp0 = (stackTop - 0x100) & ~0xFL;
    long seedLin = rt(sym("data_fd2_shared_rng_seed"));
    // evidence only: data_fd2_* globals whose value equals the data pointer of a used heap block
    TreeMap<Long, TreeSet<String>> cand = new TreeMap<>();
    for (Symbol s : st.getAllSymbols(false)) {
      String n = s.getName();
      if (!n.startsWith("data_fd2_") || s.getSymbolType() != SymbolType.LABEL) continue;
      long sa = s.getAddress().getOffset(); int o = -1;
      for (int i = 1; i < objs.length; i++) if (sa >= objs[i][0] && sa + 4 <= objs[i][0] + objs[i][1]) o = i;
      if (o < 0) continue;
      long v = rd32(rt(sa));
      if (usedBlockEnd(v) < 0) continue;
      cand.computeIfAbsent(v, k -> new TreeSet<>()).add(n);
    }
    for (Map.Entry<Long, TreeSet<String>> e : cand.entrySet())
      println(String.format("  candidate block %X: %s", e.getKey(), String.join(", ", e.getValue())));
    // owners: exactly the judge's list; each must point at a used heap block, one owner per block
    if (!ownerSpec.equals("-")) for (String n : ownerSpec.split(";")) {
      long v = rd32(rt(sym(n)));
      long end = usedBlockEnd(v);
      if (end < 0) throw new RuntimeException("owner " + n + " = " + Long.toHexString(v) + " is not a used heap block");
      if (ownerName.containsKey(v)) throw new RuntimeException("block " + Long.toHexString(v) + " listed for both " + ownerName.get(v) + " and " + n);
      owned.put(v, new long[]{end});
      ownerName.put(v, n);
    }
    if (!ptrSpec.equals("-")) for (String p : ptrSpec.split(";")) {
      Matcher m = Pattern.compile("(\\*?[A-Za-z_$][\\w$]*)\\+([0-9a-fA-F]+)").matcher(p);
      if (!m.matches()) throw new RuntimeException("bad ptr field " + p);
      ptrFields.add(m.group(1) + ":" + Long.toHexString(Long.parseLong(m.group(2), 16)));
    }
    // patches resolved to linear addresses once (heap patches go through the pointer value)
    List<long[]> patchAt = new ArrayList<>(); List<byte[]> patchVal = new ArrayList<>();
    if (!patchSpec.equals("-")) for (String p : patchSpec.split(";")) {
      Matcher m = Pattern.compile("(\\*?)([A-Za-z_$][\\w$]*)\\+([0-9a-fA-F]+)=([0-9a-fA-F]+)").matcher(p);
      if (!m.matches()) throw new RuntimeException("bad patch " + p);
      long base = m.group(1).isEmpty() ? rt(sym(m.group(2))) : rd32(rt(sym(m.group(2))));
      patchAt.add(new long[]{base + Long.parseLong(m.group(3), 16)}); patchVal.add(hex(m.group(4)));
    }
    List<long[]> argSets = new ArrayList<>(); argSets.add(new long[0]);
    if (!argSpec.equals("-")) for (String sa : argSpec.split(",")) {
      String[] r = sa.split("-"); long lo = Long.parseLong(r[0], 16), hi = r.length > 1 ? Long.parseLong(r[1], 16) : lo;
      List<long[]> nx = new ArrayList<>();
      for (long[] p : argSets) for (long v = lo; v <= hi; v++) { long[] q = Arrays.copyOf(p, p.length + 1); q[p.length] = v; nx.add(q); }
      argSets = nx;
    }
    int s0 = -1, s1 = -1;
    if (!seedSpec.equals("-")) { String[] r = seedSpec.split("-"); s0 = Integer.parseInt(r[0]); s1 = Integer.parseInt(r[1]); }

    println(String.format("%s entry=%X stack=[%X,%X) esp0=%X seed@%X owned_blocks=%d", fn, entry, stackLow, stackTop, esp0, seedLin, owned.size()));
    for (Map.Entry<Long, long[]> e : owned.entrySet()) println(String.format("  owner %s -> [%X,%X)", ownerName.get(e.getKey()), e.getKey(), e.getValue()[0]));
    EmulatorHelper emu = new EmulatorHelper(currentProgram);
    for (int off = 0; off < ram.length; off += 0x10000)
      emu.writeMemory(sp.getAddress(off), Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
    // XCHG with a memory operand (e.g. in __CHK) carries LOCK/UNLOCK markers: no effect single-threaded
    for (String op : new String[]{"LOCK", "UNLOCK"})
      emu.registerCallOtherCallback(op, new BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { return true; }
      });
    emu.getEmulator().addMemoryAccessFilter(new Recorder());
    Address sentinel = sp.getAddress(0xFFFFFFF0L);
    emu.setBreakpoint(sentinel);

    StringBuilder sb = new StringBuilder();
    long t0 = System.currentTimeMillis(); int runs = 0;
    for (long[] argv : argSets) for (int seed = s0; seed <= s1; seed++) {
      written.clear(); liveIn.clear();
      Set<Long> touched = new HashSet<>();
      for (int i = 0; i < patchAt.size(); i++) {
        emu.writeMemory(sp.getAddress(patchAt.get(i)[0]), patchVal.get(i));
        for (int k = 0; k < patchVal.get(i).length; k++) touched.add(patchAt.get(i)[0] + k);
      }
      if (seed >= 0) { emu.writeMemory(sp.getAddress(seedLin), new byte[]{(byte) seed, (byte) (seed >> 8)}); touched.add(seedLin); touched.add(seedLin + 1); }
      // cdecl frame: [esp]=return sentinel, [esp+4..]=args
      byte[] fr = new byte[4 + 4 * argv.length];
      long[] fv = new long[1 + argv.length]; fv[0] = sentinel.getOffset(); System.arraycopy(argv, 0, fv, 1, argv.length);
      for (int i = 0; i < fv.length; i++) for (int k = 0; k < 4; k++) fr[4 * i + k] = (byte) (fv[i] >> (8 * k));
      emu.writeMemory(sp.getAddress(esp0), fr);
      for (String r : new String[]{"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"}) emu.writeRegister(r, 0);
      emu.writeRegister("ESP", esp0);
      emu.writeRegister(emu.getPCRegister(), entry);
      String status = "ok"; int steps = 0;
      recording = true;
      try {
        while (true) {
          long pc = emu.getExecutionAddress().getOffset();
          if (pc == sentinel.getOffset()) break;
          if (steps >= maxSteps) { status = "maxsteps@" + Long.toHexString(pc); break; }
          if (!emu.step(monitor)) { status = "fault@" + Long.toHexString(pc) + ":" + emu.getLastError(); break; }
          steps++;
        }
      } catch (Exception e) {
        status = "error@" + Long.toHexString(emu.getExecutionAddress().getOffset()) + ":" + e.getMessage();
      }
      recording = false;
      long eax = emu.readRegister("EAX").longValue();
      String outGame = render(written, "game"), inGame = render(liveIn, "game"), outOther = render(written, "other");
      int nOther = 0, nOtherIn = 0;
      for (long x : written.keySet()) if (classify(x)[0].equals("other")) nOther++;
      for (long x : liveIn.keySet()) if (classify(x)[0].equals("other")) nOtherIn++;
      // restore every written / patched byte
      touched.addAll(written.keySet());
      for (long x : touched) if (x < ram.length) emu.writeMemory(sp.getAddress(x), new byte[]{ram[(int) x]});
      StringBuilder ak = new StringBuilder();
      for (long v : argv) ak.append(Long.toHexString(v)).append(',');
      sb.append(ak).append(seed).append('\t').append(status).append('\t').append(Long.toHexString(eax)).append('\t').append(steps)
        .append('\t').append(outGame).append('\t').append(inGame)
        .append('\t').append("other_out=" + nOther + ",other_in=" + nOtherIn).append('\t').append(outOther).append('\n');
      runs++;
    }
    Files.write(Paths.get(out), sb.toString().getBytes());
    long ms = System.currentTimeMillis() - t0;
    println("runs=" + runs + " ms=" + ms + " -> " + out);
    String[] lines = sb.toString().split("\n");
    for (int i = 0; i < Math.min(2, lines.length); i++) println(lines[i]);
    emu.dispose();
  }
}

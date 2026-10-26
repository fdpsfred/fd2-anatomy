// PROTOTYPE (throwaway) -- ticket "runtime_char 完整列舉與逐筆歸類試做", redo item 2:
// runtime check of the address-source rule. Runs functions of the ORIGINAL program (FD2.LE)
// in Ghidra's emulator from a DOSBox-X snapshot (proto_snapmap.py <prefix>.ram / .layout.json,
// same runtime layout handling as proto_emu_diff.java) and records every non-stack data access
// of every executed instruction: static pc, R/W, linear address, size. For instructions whose
// M: key got "rule" in addrsrc/keys.tsv (G, S, c) it also reads the CURRENT value of G at the
// moment of the access and writes delta = addr - value(G) - c (the rule claims delta = k*S, or
// delta = 0 when there is no index); for "direct" keys the expected address is the static
// operand moved to its runtime object. Verdicts are left to proto_addr_source_emu_check.py.
//
// args: <prefix> <spec.tsv> <out.tsv>
// spec.tsv lines: func <TAB> args <TAB> patches <TAB> maxSteps
//   args     comma list of cdecl stack args: HEX, or buf=HEXBYTES (bytes placed in a test buffer
//            beyond guest RAM, the arg is its address), or '-'
//   patches  ';' list of SYM+OFF=HEXBYTES written before the run (static global), or '-'
// Every written byte is restored after each run (runs are independent).
import ghidra.app.script.GhidraScript;
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.emulator.MemoryAccessFilter;
import ghidra.pcode.emulate.BreakCallBack;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

public class ProtoAddrSourceEmu extends GhidraScript {
  long[][] objs;
  byte[] ram;
  AddressSpace sp;
  SymbolTable st;
  long stackLow, stackTop;
  EmulatorHelper emu;

  long rt(long a) {
    for (long[] o : objs) if (a >= o[0] && a < o[0] + o[1]) return o[2] + (a - o[0]);
    throw new RuntimeException("not in an object: " + Long.toHexString(a));
  }
  long toStaticCode(long pc) { return objs[0][0] + (pc - objs[0][2]); }
  boolean inCode(long lin) { return lin >= objs[0][2] && lin < objs[0][2] + objs[0][1]; }
  long sym(String name) {
    for (String n : new String[]{name, "_" + name}) {
      List<Symbol> l = st.getGlobalSymbols(n);
      if (!l.isEmpty()) return l.get(0).getAddress().getOffset();
    }
    throw new RuntimeException("symbol not found: " + name);
  }
  long rd32(long lin) {
    return (ram[(int) lin] & 0xffL) | (ram[(int) lin + 1] & 0xffL) << 8 | (ram[(int) lin + 2] & 0xffL) << 16 | (ram[(int) lin + 3] & 0xffL) << 24;
  }
  long emu32(long lin) {
    byte[] b = emu.readMemory(sp.getAddress(lin), 4);
    return (b[0] & 0xffL) | (b[1] & 0xffL) << 8 | (b[2] & 0xffL) << 16 | (b[3] & 0xffL) << 24;
  }
  byte[] hex(String h) {
    byte[] b = new byte[h.length() / 2];
    for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(h.substring(2 * i, 2 * i + 2), 16);
    return b;
  }

  // rule rows: static pc -> {"R"/"W" -> {G static, c}} ; direct rows: static pc -> {"R"/"W" -> static operand}
  Map<Long, Map<String, long[]>> rules = new HashMap<>();
  Map<Long, Map<String, List<Long>>> direct = new HashMap<>();
  boolean recording = false;
  long curPc = 0;
  StringBuilder trace = new StringBuilder();
  String runKey = "";
  Set<Long> written = new HashSet<>();

  void access(String rw, long off, int size) {
    if (!recording) return;
    if (rw.equals("W")) for (int i = 0; i < size; i++) written.add(off + i);
    if (off >= stackLow && off < stackTop) return;
    if (inCode(off)) return;
    if (!inCode(curPc)) return;   // CRT / AIL are outside the code object only if relocated; keep game code
    long spc = toStaticCode(curPc);
    String extra = "";
    Map<String, long[]> r = rules.get(spc);
    if (r != null && r.containsKey(rw)) {
      long[] g = r.get(rw);
      long gv = emu32(rt(g[0]));
      extra = "\trule\t" + Long.toHexString(gv) + "\t" + (off - gv - g[1]);
    }
    Map<String, List<Long>> d = direct.get(spc);
    if (extra.isEmpty() && d != null && d.containsKey(rw)) {
      boolean hit = false;
      for (long s : d.get(rw)) if (rt(s) == off) hit = true;
      extra = "\tdirect\t\t" + (hit ? "0" : "miss");
    }
    trace.append(runKey).append('\t').append(Long.toHexString(spc)).append('\t').append(rw).append('\t')
      .append(Long.toHexString(off)).append('\t').append(size).append(extra).append('\n');
  }
  class Recorder extends MemoryAccessFilter {
    protected void processRead(AddressSpace spc, long off, int size, byte[] values) { if (spc.equals(sp)) access("R", off, size); }
    protected void processWrite(AddressSpace spc, long off, int size, byte[] values) { if (spc.equals(sp)) access("W", off, size); }
  }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    String prefix = a[0], specPath = a[1], out = a[2];
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    st = currentProgram.getSymbolTable();
    String js = new String(Files.readAllBytes(Paths.get(prefix + ".layout.json")));
    Matcher om = Pattern.compile("\"static_base\":\\s*(\\d+),\\s*\"size\":\\s*(\\d+),\\s*\"runtime_base\":\\s*(\\d+)").matcher(js);
    List<long[]> ol = new ArrayList<>();
    while (om.find()) ol.add(new long[]{Long.parseLong(om.group(1)), Long.parseLong(om.group(2)), Long.parseLong(om.group(3))});
    objs = ol.toArray(new long[0][]);
    ram = Files.readAllBytes(Paths.get(prefix + ".ram"));
    stackLow = rd32(rt(sym("data_crt_stk_check_stack_limit")));
    stackTop = rd32(rt(sym("data_crt_bootstrap_esp_at_entry")));
    long esp0 = (stackTop - 0x100) & ~0xFL;

    Path keys = Paths.get("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/addrsrc/keys.tsv");
    Pattern rp = Pattern.compile("G=([0-9a-f]+) S=(\\S+) c=0x([0-9a-f]+)");
    for (String line : Files.readAllLines(keys)) {
      String[] f = line.split("\t", -1);
      if (!f[0].startsWith("M:")) continue;
      long pc = Long.parseLong(f[0].substring(2, 10), 16);
      String rw = f[0].substring(11);
      if (f[2].equals("rule")) {
        Matcher m = rp.matcher(f[3]);
        if (!m.find()) throw new RuntimeException("bad rule detail " + line);
        rules.computeIfAbsent(pc, k -> new HashMap<>()).put(rw, new long[]{Long.parseLong(m.group(1), 16), Long.parseLong(m.group(3), 16)});
      }
    }
    // direct operands from the universe (all ABS rows, whatever their rule outcome)
    for (String line : Files.readAllLines(Paths.get("C:/Users/fdpsf/Documents/fd2-anatomy/workspace/src_ghidra_refine/enum_raw.tsv"))) {
      String[] f = line.split("\t", -1);
      if (!f[0].equals("ABSR") && !f[0].equals("ABSW")) continue;
      long pc = Long.parseLong(f[3], 16);
      direct.computeIfAbsent(pc, k -> new HashMap<>()).computeIfAbsent(f[0].equals("ABSR") ? "R" : "W", k -> new ArrayList<>()).add(Long.parseLong(f[8], 16));
    }

    emu = new EmulatorHelper(currentProgram);
    for (int off = 0; off < ram.length; off += 0x10000)
      emu.writeMemory(sp.getAddress(off), Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
    for (String op : new String[]{"LOCK", "UNLOCK"})
      emu.registerCallOtherCallback(op, new BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { return true; }
      });
    // A software interrupt (DOS / DPMI call inside the CRT) cannot be emulated: the run stops
    // there with status fault@<static pc>; every access executed before it is still checked.
    emu.getEmulator().addMemoryAccessFilter(new Recorder());
    Address sentinel = sp.getAddress(0xFFFFFFF0L);
    emu.setBreakpoint(sentinel);
    StringBuilder summary = new StringBuilder();
    int runNo = 0;
    for (String spec : Files.readAllLines(Paths.get(specPath))) {
      if (spec.isBlank() || spec.startsWith("#")) continue;
      String[] s = spec.split("\t");
      String fn = s[0];
      int maxSteps = Integer.parseInt(s[3]);
      long entry = rt(sym(fn));
      long buf = ram.length + 0x1000L * runNo;
      List<Long> argv = new ArrayList<>();
      if (!s[1].equals("-")) for (String x : s[1].split(",")) {
        if (x.startsWith("buf=")) { byte[] b = hex(x.substring(4)); emu.writeMemory(sp.getAddress(buf), b); argv.add(buf); buf += (b.length + 15) & ~15; }
        else argv.add(Long.parseLong(x, 16));
      }
      written.clear();
      if (!s[2].equals("-")) for (String p : s[2].split(";")) {
        Matcher m = Pattern.compile("([A-Za-z_$][\\w$]*)\\+([0-9a-fA-F]+)=([0-9a-fA-F]+)").matcher(p);
        if (!m.matches()) throw new RuntimeException("bad patch " + p);
        long at = rt(sym(m.group(1))) + Long.parseLong(m.group(2), 16);
        byte[] v = hex(m.group(3));
        emu.writeMemory(sp.getAddress(at), v);
        for (int k = 0; k < v.length; k++) written.add(at + k);
      }
      byte[] fr = new byte[4 + 4 * argv.size()];
      long[] fv = new long[1 + argv.size()];
      fv[0] = sentinel.getOffset();
      for (int i = 0; i < argv.size(); i++) fv[i + 1] = argv.get(i);
      for (int i = 0; i < fv.length; i++) for (int k = 0; k < 4; k++) fr[4 * i + k] = (byte) (fv[i] >> (8 * k));
      emu.writeMemory(sp.getAddress(esp0), fr);
      for (String r : new String[]{"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"}) emu.writeRegister(r, 0);
      emu.writeRegister("ESP", esp0);
      emu.writeRegister(emu.getPCRegister(), entry);
      runKey = runNo + ":" + fn + "(" + s[1] + ")";
      String status = "ok";
      int steps = 0;
      recording = true;
      try {
        while (true) {
          long pc = emu.getExecutionAddress().getOffset();
          if (pc == sentinel.getOffset()) break;
          if (steps >= maxSteps) { status = "maxsteps@" + Long.toHexString(inCode(pc) ? toStaticCode(pc) : pc); break; }
          curPc = pc;
          if (!emu.step(monitor)) { status = "fault@" + Long.toHexString(inCode(pc) ? toStaticCode(pc) : pc) + ":" + emu.getLastError(); break; }
          steps++;
        }
      } catch (Exception e) {
        status = "error:" + e.getMessage();
      }
      recording = false;
      for (long x : written) if (x < ram.length) emu.writeMemory(sp.getAddress(x), new byte[]{ram[(int) x]});
      summary.append(runKey).append('\t').append(status).append('\t').append(steps).append('\n');
      println(runKey + " " + status + " steps=" + steps);
      runNo++;
    }
    Files.write(Paths.get(out), ("run\tpc\trw\taddr\tsize\tkind\tgval\tdelta\n" + trace).getBytes());
    Files.write(Paths.get(out.replace(".tsv", "_runs.tsv")), summary.toString().getBytes());
    emu.dispose();
  }
}

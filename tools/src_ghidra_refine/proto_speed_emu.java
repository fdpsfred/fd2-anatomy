// PROTOTYPE (src-ghidra-refine 18): count the instructions one call executes in the CURRENT
// program (original FD2.LE or the rebuild) starting from a DOSBox-X snapshot, split into
// "frames" at every call of a frame-marker function, attributed to the function each
// instruction belongs to. Evidence for judging speed differences; it decides nothing.
//
// Setup as proto_emu_diff.java: the whole guest RAM (proto_snapmap.py <prefix>.ram) is loaded,
// symbols are looked up BY NAME in the current program and moved to runtime addresses with
// the layout's per-object bases; cdecl frame with a sentinel return address.
//
// Counting (per emulator step = one instruction execution):
//   ins     instructions executed; a REP-prefixed string instruction counts once per
//           execution, its further iterations go to rep
//   rep     extra iterations of REP string instructions (Ghidra's emulator steps a REP
//           instruction once per iteration: a step whose PC equals the previous step's PC on
//           a REP instruction is an iteration). DOSBox-X charges one cycle per iteration.
//   in/out  I/O port accesses (emulated as no-ops, port reads return 0); swi = INT n (the run
//           stops there: status "swi@pc")
// Frame markers (';' list, e.g. fd2_wait_one_bios_tick;fd2_wait_n_bios_ticks): the call is
// not executed (stub: pop the return address plus the callee's own RET n), the frame ends.
// Stubs (';' list): same skip, not a frame boundary (vendor / sound calls the judge chose to
// leave out; listed in the output so the exclusion is explicit). Stop (';' list): reaching
// the entry of one of these ends the run with status "stop:<name>".
// args: <prefix> <function> <out.tsv> <maxSteps> <args hex,...|-> <markers|-> <stubs|-> <stop|->
//       [patch SYM+OFF=HEX;...|-] [per-call log fn=KINDS;...|-  (-> <out.tsv>.calls)]
// Output TSV: '#' header lines (status, per-frame totals), then per frame and function:
//   frame  function  ins  rep
import ghidra.app.script.GhidraScript;
import ghidra.app.emulator.EmulatorHelper;
import ghidra.pcode.emulate.BreakCallBack;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.listing.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

public class ProtoSpeedEmu extends GhidraScript {
  long[][] objs;            // {static_base, size, runtime_base}
  byte[] ram;
  AddressSpace sp;
  SymbolTable st;

  long rt(long a) {
    for (long[] o : objs) if (a >= o[0] && a < o[0] + o[1]) return o[2] + (a - o[0]);
    throw new RuntimeException("not in an object: " + Long.toHexString(a));
  }
  long toStatic(long lin) {
    for (long[] o : objs) if (lin >= o[2] && lin < o[2] + o[1]) return o[0] + (lin - o[2]);
    return -1;
  }
  long sym(String names) {
    for (String name : names.split("[|]")) for (String n : new String[]{name, "_" + name}) {
      List<Symbol> l = st.getGlobalSymbols(n);
      if (!l.isEmpty()) return l.get(0).getAddress().getOffset();
    }
    throw new RuntimeException("symbol not found: " + names);
  }
  long rd32(long lin) {
    return (ram[(int) lin] & 0xffL) | (ram[(int) lin + 1] & 0xffL) << 8 | (ram[(int) lin + 2] & 0xffL) << 16 | (ram[(int) lin + 3] & 0xffL) << 24;
  }
  // bytes the callee pops itself: operand of its RET (every RET of the body must agree)
  int retPop(Function f) {
    int pop = -1;
    for (Instruction in : currentProgram.getListing().getInstructions(f.getBody(), true)) {
      if (!in.getMnemonicString().startsWith("RET")) continue;
      int n = in.getNumOperands() == 0 ? 0 : (int) in.getScalar(0).getValue();
      if (pop >= 0 && pop != n) throw new RuntimeException(f.getName() + ": RETs disagree");
      pop = n;
    }
    if (pop < 0) throw new RuntimeException(f.getName() + ": no RET");
    return pop;
  }
  long rd(EmulatorHelper emu, long addr, int n) {
    byte[] b = emu.readMemory(sp.getAddress(addr), n);
    long v = 0;
    for (int i = n - 1; i >= 0; i--) v = v << 8 | (b[i] & 0xffL);
    return v;
  }
  byte[] hex(String h) {
    byte[] b = new byte[h.length() / 2];
    for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(h.substring(2 * i, 2 * i + 2), 16);
    return b;
  }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    String prefix = a[0], fn = a[1], out = a[2];
    long maxSteps = Long.parseLong(a[3]);
    String argSpec = a[4], markSpec = a[5], stubSpec = a[6], stopSpec = a[7];
    String patchSpec = a.length > 8 ? a[8] : "-";
    // per-call log (a[9], optional): "fn=KINDS;fn=KINDS", one KIND letter per stack argument:
    // v = value, p / P = FNV hash of the 256 / 1024 bytes it points to, x = ignored (e.g. a destination
    // pointer whose value differs between executables). Every call of fn (entry .. return to
    // the caller with the stack popped back) is logged with its fingerprint, ins and rep.
    String callSpec = a.length > 9 ? a[9] : "-";
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    st = currentProgram.getSymbolTable();
    FunctionManager fm = currentProgram.getFunctionManager();
    String js = new String(Files.readAllBytes(Paths.get(prefix + ".layout.json")));
    Matcher om = Pattern.compile("\"static_base\":\\s*(\\d+),\\s*\"size\":\\s*(\\d+),\\s*\"runtime_base\":\\s*(\\d+)").matcher(js);
    List<long[]> ol = new ArrayList<>();
    while (om.find()) ol.add(new long[]{Long.parseLong(om.group(1)), Long.parseLong(om.group(2)), Long.parseLong(om.group(3))});
    objs = ol.toArray(new long[0][]);
    ram = Files.readAllBytes(Paths.get(prefix + ".ram"));

    long entry = rt(sym(fn));
    long stackTop = rd32(rt(sym("_STACKTOP|data_crt_bootstrap_esp_at_entry")));
    long esp0 = (stackTop - 0x100) & ~0xFL;
    // runtime entry -> {name, pop, kind}; kind 0 = marker, 1 = stub, 2 = stop
    Map<Long, Object[]> special = new HashMap<>();
    String[][] specs = {markSpec.split(";"), stubSpec.split(";"), stopSpec.split(";")};
    for (int k = 0; k < 3; k++) for (String n : specs[k]) {
      if (n.equals("-") || n.isEmpty()) continue;
      Function f = fm.getFunctionAt(sp.getAddress(sym(n)));
      if (f == null) throw new RuntimeException("no function at " + n);
      special.put(rt(f.getEntryPoint().getOffset()), new Object[]{n, k == 2 ? 0 : retPop(f), k});
    }

    EmulatorHelper emu = new EmulatorHelper(currentProgram);
    for (int off = 0; off < ram.length; off += 0x10000)
      emu.writeMemory(sp.getAddress(off), Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
    if (!patchSpec.equals("-")) for (String p : patchSpec.split(";")) {
      Matcher m = Pattern.compile("([A-Za-z_$][\\w$]*)\\+([0-9a-fA-F]+)=([0-9a-fA-F]+)").matcher(p);
      if (!m.matches()) throw new RuntimeException("bad patch " + p);
      emu.writeMemory(sp.getAddress(rt(sym(m.group(1))) + Long.parseLong(m.group(2), 16)), hex(m.group(3)));
    }
    final long[] io = new long[3];   // in, out, swi
    final boolean[] swi = new boolean[1];
    for (String op : new String[]{"LOCK", "UNLOCK"})
      emu.registerCallOtherCallback(op, new BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { return true; }
      });
    emu.registerCallOtherCallback("in", new BreakCallBack() {
      public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) {
        io[0]++;
        ghidra.program.model.pcode.Varnode v = o.getOutput();
        if (v != null) emu.getEmulator().getMemState().setValue(v, 0);
        return true;
      }
    });
    emu.registerCallOtherCallback("out", new BreakCallBack() {
      public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { io[1]++; return true; }
    });
    emu.registerCallOtherCallback("swi", new BreakCallBack() {
      public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { io[2]++; swi[0] = true; return true; }
    });
    Address sentinel = sp.getAddress(0xFFFFFFF0L);

    String[] argv = argSpec.equals("-") ? new String[0] : argSpec.split(",");
    byte[] fr = new byte[4 + 4 * argv.length];
    long[] fv = new long[1 + argv.length];
    fv[0] = sentinel.getOffset();
    for (int i = 0; i < argv.length; i++) fv[1 + i] = Long.parseLong(argv[i], 16);
    for (int i = 0; i < fv.length; i++) for (int k = 0; k < 4; k++) fr[4 * i + k] = (byte) (fv[i] >> (8 * k));
    emu.writeMemory(sp.getAddress(esp0), fr);
    for (String r : new String[]{"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"}) emu.writeRegister(r, 0);
    emu.writeRegister("ESP", esp0);
    emu.writeRegister(emu.getPCRegister(), entry);

    // frame -> function -> {ins, rep}
    List<TreeMap<String, long[]>> frames = new ArrayList<>();
    List<String> frameEnd = new ArrayList<>();
    frames.add(new TreeMap<>());
    Map<Long, String> fnCache = new HashMap<>();
    Map<Long, Boolean> repCache = new HashMap<>();
    Map<String, Long> stubCalls = new TreeMap<>();
    Map<Long, String[]> tracked = new HashMap<>();     // runtime entry -> {name, kinds}
    if (!callSpec.equals("-")) for (String t : callSpec.split(";")) {
      String[] kv = t.split("=");
      tracked.put(rt(sym(kv[0])), new String[]{kv[0], kv.length > 1 ? kv[1] : ""});
    }
    Deque<Object[]> open = new ArrayDeque<>();          // {name, fp, retAddr, espAfter, ins0, rep0}
    List<String> callLog = new ArrayList<>();
    final long[] tot = new long[2];
    Map<String, Integer> callSeq = new HashMap<>();
    String status = "ok";
    long steps = 0, prevPc = -1;
    long t0 = System.currentTimeMillis();
    try {
      while (true) {
        long pc = emu.getExecutionAddress().getOffset();
        if (pc == sentinel.getOffset()) break;
        while (!open.isEmpty() && pc == (Long) open.peek()[2]
               && emu.readRegister("ESP").longValue() == (Long) open.peek()[3]) {
          Object[] o = open.pop();
          int seq = callSeq.merge((String) o[0], 1, Integer::sum) - 1;
          callLog.add(o[0] + "\t" + seq + "\t" + (frames.size() - 1) + "\t" + o[1] + "\t"
                      + (tot[0] - (Long) o[4]) + "\t" + (tot[1] - (Long) o[5]));
        }
        String[] tk = tracked.get(pc);
        if (tk != null) {
          long esp = emu.readRegister("ESP").longValue();
          StringBuilder fp = new StringBuilder();
          for (int i = 0; i < tk[1].length(); i++) {
            long v = rd(emu, esp + 4 + 4 * i, 4);
            char k = tk[1].charAt(i);
            if (i > 0) fp.append(',');
            if (k == 'v') fp.append(Long.toHexString(v));
            else if (k == 'p' || k == 'P') {
              byte[] d = emu.readMemory(sp.getAddress(v), k == 'p' ? 256 : 1024);
              long h = 0xcbf29ce484222325L;
              for (byte b : d) { h ^= (b & 0xff); h *= 0x100000001b3L; }
              fp.append("#").append(Long.toHexString(h));
            } else fp.append("x");
          }
          open.push(new Object[]{tk[0], fp.toString(), rd(emu, esp, 4), esp + 4, tot[0], tot[1]});
        }
        Object[] spc = special.get(pc);
        if (spc != null) {
          int kind = (Integer) spc[2];
          if (kind == 2) { status = "stop:" + spc[0]; break; }
          long esp = emu.readRegister("ESP").longValue();
          byte[] rb = emu.readMemory(sp.getAddress(esp), 4);
          long ret = (rb[0] & 0xffL) | (rb[1] & 0xffL) << 8 | (rb[2] & 0xffL) << 16 | (rb[3] & 0xffL) << 24;
          emu.writeRegister("ESP", esp + 4 + (Integer) spc[1]);
          emu.writeRegister(emu.getPCRegister(), ret);
          stubCalls.merge((String) spc[0], 1L, Long::sum);
          if (kind == 0) { frameEnd.add((String) spc[0]); frames.add(new TreeMap<>()); }
          prevPc = -1;
          continue;
        }
        if (steps >= maxSteps) { status = "maxsteps@" + Long.toHexString(pc); break; }
        String name = fnCache.computeIfAbsent(pc, x -> {
          long s = toStatic(x);
          Function f = s < 0 ? null : fm.getFunctionContaining(sp.getAddress(s));
          return f == null ? "?" + Long.toHexString(s) : f.getName();
        });
        boolean isRep = repCache.computeIfAbsent(pc, x -> {
          long s = toStatic(x);
          Instruction in = s < 0 ? null : currentProgram.getListing().getInstructionAt(sp.getAddress(s));
          return in != null && in.toString().contains("REP");
        });
        long[] c = frames.get(frames.size() - 1).computeIfAbsent(name, k -> new long[2]);
        if (isRep && pc == prevPc) { c[1]++; tot[1]++; } else { c[0]++; tot[0]++; }
        prevPc = pc;
        if (!emu.step(monitor)) { status = "fault@" + Long.toHexString(pc) + ":" + emu.getLastError(); break; }
        steps++;
        if (swi[0]) { status = "swi@" + Long.toHexString(pc) + "(" + name + ")"; break; }
      }
    } catch (Exception e) {
      status = "error@" + Long.toHexString(emu.getExecutionAddress().getOffset()) + ":" + e.getMessage();
    }
    StringBuilder sb = new StringBuilder();
    sb.append("# function=").append(fn).append(" args=").append(argSpec).append(" status=").append(status)
      .append(" steps=").append(steps).append(" in=").append(io[0]).append(" out=").append(io[1])
      .append(" swi=").append(io[2]).append(" ms=").append(System.currentTimeMillis() - t0).append('\n');
    sb.append("# stub calls: ").append(stubCalls).append('\n');
    for (int i = 0; i < frames.size(); i++) {
      long ti = 0, tr = 0;
      for (long[] c : frames.get(i).values()) { ti += c[0]; tr += c[1]; }
      sb.append(String.format("# frame %d ins=%d rep=%d end=%s%n", i, ti, tr, i < frameEnd.size() ? frameEnd.get(i) : status));
    }
    for (int i = 0; i < frames.size(); i++)
      for (Map.Entry<String, long[]> e : frames.get(i).entrySet())
        sb.append(i).append('\t').append(e.getKey()).append('\t').append(e.getValue()[0]).append('\t').append(e.getValue()[1]).append('\n');
    if (!tracked.isEmpty()) {
      StringBuilder cl = new StringBuilder("# function\tseq\tframe\tfingerprint\tins\trep\n");
      for (String l : callLog) cl.append(l).append('\n');
      for (Object[] o : open) cl.append("# still open: ").append(o[0]).append('\n');
      Files.write(Paths.get(out + ".calls"), cl.toString().getBytes());
      sb.append("# per-call log: ").append(callLog.size()).append(" calls -> ").append(out).append(".calls\n");
    }
    Files.write(Paths.get(out), sb.toString().getBytes());
    for (String l : sb.toString().split("\n")) if (l.startsWith("#")) println(l);
    emu.dispose();
  }
}

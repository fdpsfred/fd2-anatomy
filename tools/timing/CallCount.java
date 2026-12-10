// CallCount.java -- the counting emulator of tools/timing (per-call instruction counts). Runs a
// sequence of driver calls from one snapshot's guest RAM in Ghidra's EmulatorHelper, counts every
// instruction executed, attributes it to the function it belongs to, and logs every call of the
// tracked functions with its input fingerprint and its counts. It knows nothing about symbols or
// about which executable the RAM came from: tools/timing/timing.py resolves every name to a linear
// address and turns the raw fingerprint fields into layout-independent ones. Read-only on the
// program, which only supplies the language (x86:LE:32:watcom).
//
// Counting, per emulator step (one instruction execution):
//   ins   instructions executed; a REP-prefixed string instruction counts once per execution
//   rep   every further step at the same REP string instruction: Ghidra's x86 semantics run one
//         iteration per step and branch back to the instruction, whose step with ECX = 0 only
//         ends it, so rep equals the number of iterations (ECX = n gives 1 ins + n rep). The
//         prefix is decoded from the bytes in emulator memory.
// INT n / INT3 / INTO (opcodes CD / CC / CE after any prefixes) are not executed: the driver call
// stops there with status swi.
// The state carries over from one driver call to the next (the snapshot is loaded once).
//
// args: <job.txt>
// Job file, one directive per line (numbers hex unless noted):
//   ram PATH                 gzip-compressed guest RAM (byte i = linear address i)
//   out PATH                 output TSV
//   esp ADDR                 ESP at every driver call's entry; [ESP] = return sentinel
//   maxsteps N               (decimal) instruction budget per driver call
//   code LO HI               linear range of the code object: instructions outside it are "?"
//   fn ADDR NAME             a function entry, for attribution (nearest entry at or below PC)
//   stub ADDR POP KIND NAME [EFFECT...]
//                            not executed: return to the caller at once, also popping POP
//                            argument bytes (its RET n); KIND marker = a frame boundary
//                            (a BIOS-tick wait), stub = only skipped. EFFECTs, applied at every
//                            call in the order written: eax=VALUE sets EAX (the return value),
//                            w:ADDR:BYTES writes BYTES (hex) at ADDR
//   track ADDR NAME ITEMS    log every call; ITEMS ('-' = none), comma-separated:
//                              aI        stack argument I (raw dword)
//                              r:REG     register value at entry
//                              hI:LEN    FNV-1a of LEN bytes argument I points to
//                              H:REG:LEN FNV-1a of LEN bytes REG points to
//                              m:ADDR:LEN FNV-1a of LEN bytes at ADDR
//                              seq       index of this function's call within the driver call
//                              drv       index of the driver call
//   mark ADDR                an instruction that is executed but not counted (the jump into an
//                            epilogue shared with another function that only one side has):
//                            its executions are reported per driver call instead
//   write ADDR BYTES         written when reached in the sequence (BYTES hex)
//   call ENTRY ARGS          a driver call: ARGS = comma-separated 32-bit values, or '-'
// Output lines (tab-separated):
//   D drv status steps ins rep in out frames ms      one per driver call executed
//   F drv frame function ins rep                     per driver call, frame and function
//   C drv seq function ins rep fields               one per tracked call ('|'-joined fields)
//   S drv stub count                                 stubbed calls per driver call
//   O drv function                                   a tracked call still open at the end
//   M drv address count                              executions of a marked instruction (not in any count)
// status: ok | maxsteps@PC | swi@PC | fault@PC:message | error@PC:message. After a driver call
// that is not ok the later ones are not run (the state they would start from is unknown).
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.script.GhidraScript;
import ghidra.pcode.emulate.BreakCallBack;
import ghidra.program.model.address.AddressSpace;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.*;
import java.util.zip.GZIPInputStream;

public class CallCount extends GhidraScript {
  static final long SENTINEL = 0xFFFFFFF0L;
  static final Set<Integer> PREFIX = new HashSet<>(Arrays.asList(
      0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65, 0x66, 0x67, 0xF0, 0xF2, 0xF3));
  static final Set<Integer> STRING_OP = new HashSet<>(Arrays.asList(
      0x6C, 0x6D, 0x6E, 0x6F, 0xA4, 0xA5, 0xA6, 0xA7, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF));

  AddressSpace sp;
  EmulatorHelper emu;

  static byte[] hex(String h) {
    if (h.length() % 2 != 0) throw new IllegalArgumentException("odd hex string " + h);
    byte[] b = new byte[h.length() / 2];
    for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(h.substring(2 * i, 2 * i + 2), 16);
    return b;
  }

  long rd32(long a) {
    byte[] b = emu.readMemory(sp.getAddress(a), 4);
    return (b[0] & 0xffL) | (b[1] & 0xffL) << 8 | (b[2] & 0xffL) << 16 | (b[3] & 0xffL) << 24;
  }

  String fnv(long a, int n) {
    byte[] d = emu.readMemory(sp.getAddress(a & 0xFFFFFFFFL), n);
    long h = 0xcbf29ce484222325L;
    for (byte b : d) { h ^= (b & 0xff); h *= 0x100000001b3L; }
    return String.format("#%016x", h);
  }

  boolean isInterrupt(long pc) {
    byte[] b = emu.readMemory(sp.getAddress(pc), 15);
    for (byte x : b) {
      int v = x & 0xff;
      if (PREFIX.contains(v)) continue;
      return v == 0xCD || v == 0xCC || v == 0xCE;
    }
    return false;
  }

  boolean isRepString(long pc) {
    byte[] b = emu.readMemory(sp.getAddress(pc), 15);
    boolean rep = false;
    for (byte x : b) {
      int v = x & 0xff;
      if (PREFIX.contains(v)) { if (v == 0xF2 || v == 0xF3) rep = true; continue; }
      return rep && STRING_OP.contains(v);
    }
    return false;
  }

  static class Track { String name; String[] items; }
  static class Stub { int pop; boolean marker; String name; Long eax; List<Object[]> writes = new ArrayList<>(); }
  static class Open { Track t; String fields; long ret, espAfter, ins0, rep0; int seq; }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 1) throw new IllegalArgumentException("usage: CallCount <job.txt>");
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    String ramPath = null, outPath = null;
    long esp0 = -1, codeLo = 0, codeHi = 0;
    int maxSteps = -1;
    TreeMap<Long, String> fns = new TreeMap<>();
    Map<Long, Stub> stubs = new HashMap<>();
    Map<Long, Track> tracks = new HashMap<>();
    java.util.Set<Long> marks = new java.util.HashSet<>();
    List<String[]> seq = new ArrayList<>();          // write / call directives in order
    for (String line : Files.readAllLines(Paths.get(a[0]), StandardCharsets.UTF_8)) {
      if (line.isEmpty()) continue;
      String[] f = line.split(" ");
      switch (f[0]) {
        case "ram": ramPath = f[1]; break;
        case "out": outPath = f[1]; break;
        case "esp": esp0 = Long.parseLong(f[1], 16); break;
        case "maxsteps": maxSteps = Integer.parseInt(f[1]); break;
        case "code": codeLo = Long.parseLong(f[1], 16); codeHi = Long.parseLong(f[2], 16); break;
        case "fn": fns.put(Long.parseLong(f[1], 16), f[2]); break;
        case "stub": {
          Stub s = new Stub();
          s.pop = Integer.parseInt(f[2], 16);
          if (!f[3].equals("marker") && !f[3].equals("stub")) throw new IllegalArgumentException(line);
          s.marker = f[3].equals("marker");
          s.name = f[4];
          for (int i = 5; i < f.length; i++) {
            if (f[i].startsWith("eax=")) s.eax = Long.parseLong(f[i].substring(4), 16);
            else if (f[i].startsWith("w:")) {
              String[] w = f[i].split(":");
              if (w.length != 3) throw new IllegalArgumentException(line);
              s.writes.add(new Object[]{Long.parseLong(w[1], 16), hex(w[2])});
            } else throw new IllegalArgumentException(line);
          }
          stubs.put(Long.parseLong(f[1], 16), s);
          break;
        }
        case "track": {
          Track t = new Track();
          t.name = f[2];
          t.items = f[3].equals("-") ? new String[0] : f[3].split(",");
          tracks.put(Long.parseLong(f[1], 16), t);
          break;
        }
        case "mark": marks.add(Long.parseLong(f[1], 16)); break;
        case "write": case "call":
          if (f.length != 3 || f[2].isEmpty()) throw new IllegalArgumentException("bad directive: " + line);
          seq.add(f);
          break;
        default: throw new IllegalArgumentException("unknown job directive: " + line);
      }
    }
    if (ramPath == null || outPath == null || esp0 < 0 || maxSteps < 0 || codeHi <= codeLo)
      throw new IllegalArgumentException("job needs ram, out, esp, maxsteps and code");
    for (long k : tracks.keySet())
      if (stubs.containsKey(k)) throw new IllegalArgumentException("tracked and stubbed: " + tracks.get(k).name);

    byte[] ram;
    try (InputStream in = new GZIPInputStream(Files.newInputStream(Paths.get(ramPath)))) {
      ByteArrayOutputStream bo = new ByteArrayOutputStream(1 << 24);
      byte[] buf = new byte[1 << 16];
      for (int n; (n = in.read(buf)) > 0; ) bo.write(buf, 0, n);
      ram = bo.toByteArray();
    }
    emu = new EmulatorHelper(currentProgram);
    StringBuilder sb = new StringBuilder();
    try {
      for (int off = 0; off < ram.length; off += 0x10000)
        emu.writeMemory(sp.getAddress(off), Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
      final long[] io = new long[2];
      final String[] swi = new String[1];
      // a memory-operand XCHG (the CRT's __CHK) carries LOCK / UNLOCK markers
      for (String op : new String[]{"LOCK", "UNLOCK"})
        emu.registerCallOtherCallback(op, new BreakCallBack() {
          public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { return true; }
        });
      // I/O ports: no device behind them; a read returns 0
      emu.registerCallOtherCallback("in", new BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) {
          io[0]++;
          if (o.getOutput() != null) emu.getEmulator().getMemState().setValue(o.getOutput(), 0);
          return true;
        }
      });
      emu.registerCallOtherCallback("out", new BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { io[1]++; return true; }
      });
      // a software interrupt (DOS, DPMI, BIOS) cannot be emulated: the driver call stops there
      emu.registerCallOtherCallback("swi", new BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { swi[0] = "swi"; return true; }
      });
      final long lo = codeLo, hi = codeHi;
      Map<Long, Boolean> repCache = new HashMap<>(), intCache = new HashMap<>();
      Map<Long, String> fnCache = new HashMap<>();
      int drv = -1;
      long t0 = System.currentTimeMillis();
      boolean stopped = false;
      for (String[] d : seq) {
        if (d[0].equals("write")) {
          emu.writeMemory(sp.getAddress(Long.parseLong(d[1], 16)), hex(d[2]));
          continue;
        }
        drv++;
        long entry = Long.parseLong(d[1], 16);
        String[] av = d[2].equals("-") ? new String[0] : d[2].split(",");
        byte[] fr = new byte[4 + 4 * av.length];
        for (int i = 0; i <= av.length; i++) {
          long v = i == 0 ? SENTINEL : Long.parseLong(av[i - 1], 16);
          for (int k = 0; k < 4; k++) fr[4 * i + k] = (byte) (v >> (8 * k));
        }
        emu.writeMemory(sp.getAddress(esp0), fr);
        for (String reg : new String[]{"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"}) emu.writeRegister(reg, 0);
        emu.writeRegister("DF", 0);
        emu.writeRegister("ESP", esp0);
        emu.writeRegister(emu.getPCRegister(), entry);
        io[0] = io[1] = 0;
        swi[0] = null;
        List<TreeMap<String, long[]>> frames = new ArrayList<>();
        frames.add(new TreeMap<>());
        Map<String, Long> stubCalls = new TreeMap<>();
        Map<Long, Long> markRuns = new TreeMap<>();
        Map<String, Integer> callSeq = new HashMap<>();
        Deque<Open> open = new ArrayDeque<>();
        long ins = 0, rep = 0, steps = 0, prevPc = -1;
        long td = System.currentTimeMillis();
        String status = "ok";
        try {
          while (true) {
            long pc = emu.getExecutionAddress().getOffset();
            long esp = emu.readRegister("ESP").longValue();
            while (!open.isEmpty() && pc == open.peek().ret && esp >= open.peek().espAfter) {
              Open o = open.pop();
              sb.append("C\t").append(drv).append('\t').append(o.seq).append('\t').append(o.t.name)
                .append('\t').append(ins - o.ins0).append('\t').append(rep - o.rep0).append('\t')
                .append(o.fields).append('\n');
            }
            if (pc == SENTINEL) break;
            Track t = tracks.get(pc);
            if (t != null && pc != prevPc) {
              Open o = new Open();
              o.t = t;
              o.seq = callSeq.merge(t.name, 1, Integer::sum) - 1;
              List<String> fl = new ArrayList<>();
              for (String it : t.items) {
                String[] p = it.split(":");
                if (it.equals("seq")) fl.add(Integer.toString(o.seq));
                else if (it.equals("drv")) fl.add(Integer.toString(drv));
                else if (p[0].startsWith("a")) fl.add(Long.toHexString(rd32(esp + 4 + 4 * Integer.parseInt(p[0].substring(1)))));
                else if (p[0].equals("r")) fl.add(Long.toHexString(emu.readRegister(p[1]).longValue()));
                else if (p[0].startsWith("h")) fl.add(fnv(rd32(esp + 4 + 4 * Integer.parseInt(p[0].substring(1))), Integer.parseInt(p[1], 16)));
                else if (p[0].equals("H")) fl.add(fnv(emu.readRegister(p[1]).longValue(), Integer.parseInt(p[2], 16)));
                else if (p[0].equals("m")) fl.add(fnv(Long.parseLong(p[1], 16), Integer.parseInt(p[2], 16)));
                else throw new IllegalArgumentException("bad track item " + it);
              }
              o.fields = String.join("|", fl);
              o.ret = rd32(esp);
              o.espAfter = esp + 4;
              o.ins0 = ins;
              o.rep0 = rep;
              open.push(o);
            }
            Stub s = stubs.get(pc);
            if (s != null) {
              emu.writeRegister("ESP", esp + 4 + s.pop);
              emu.writeRegister(emu.getPCRegister(), rd32(esp));
              for (Object[] w : s.writes) emu.writeMemory(sp.getAddress((Long) w[0]), (byte[]) w[1]);
              if (s.eax != null) emu.writeRegister("EAX", s.eax);
              stubCalls.merge(s.name, 1L, Long::sum);
              if (s.marker) frames.add(new TreeMap<>());
              prevPc = -1;
              continue;
            }
            if (steps >= maxSteps) { status = "maxsteps@" + Long.toHexString(pc); break; }
            String name = fnCache.computeIfAbsent(pc, x -> {
              if (x < lo || x >= hi) return "?" + Long.toHexString(x);
              Map.Entry<Long, String> e = fns.floorEntry(x);
              return e == null ? "?" + Long.toHexString(x) : e.getValue();
            });
            if (intCache.computeIfAbsent(pc, this::isInterrupt)) { status = "swi@" + Long.toHexString(pc); break; }
            boolean isRep = repCache.computeIfAbsent(pc, this::isRepString);
            long[] c = frames.get(frames.size() - 1).computeIfAbsent(name, k -> new long[2]);
            if (marks.contains(pc)) markRuns.merge(pc, 1L, Long::sum);
            else if (isRep && pc == prevPc) { c[1]++; rep++; } else { c[0]++; ins++; }
            prevPc = pc;
            if (!emu.step(monitor)) {
              status = "fault@" + Long.toHexString(pc) + ":" + String.valueOf(emu.getLastError()).replaceAll("\\s+", " ");
              break;
            }
            steps++;
            if (swi[0] != null) { status = "swi@" + Long.toHexString(pc); break; }
          }
        } catch (Exception e) {
          status = "error@" + Long.toHexString(emu.getExecutionAddress().getOffset()) + ":"
              + String.valueOf(e.getMessage()).replaceAll("\\s+", " ");
        }
        sb.append("D\t").append(drv).append('\t').append(status).append('\t').append(steps).append('\t')
          .append(ins).append('\t').append(rep).append('\t').append(io[0]).append('\t').append(io[1])
          .append('\t').append(frames.size()).append('\t').append(System.currentTimeMillis() - td).append('\n');
        for (int i = 0; i < frames.size(); i++)
          for (Map.Entry<String, long[]> e : frames.get(i).entrySet())
            sb.append("F\t").append(drv).append('\t').append(i).append('\t').append(e.getKey()).append('\t')
              .append(e.getValue()[0]).append('\t').append(e.getValue()[1]).append('\n');
        for (Map.Entry<String, Long> e : stubCalls.entrySet())
          sb.append("S\t").append(drv).append('\t').append(e.getKey()).append('\t').append(e.getValue()).append('\n');
        for (Map.Entry<Long, Long> e : markRuns.entrySet())
          sb.append("M\t").append(drv).append('\t').append(Long.toHexString(e.getKey())).append('\t').append(e.getValue()).append('\n');
        for (Open o : open) sb.append("O\t").append(drv).append('\t').append(o.t.name).append('\n');
        if (!status.equals("ok")) { stopped = true; break; }
      }
      Files.write(Paths.get(outPath), sb.toString().getBytes(StandardCharsets.UTF_8));
      println("CallCount drivers=" + (drv + 1) + (stopped ? " stopped" : "") + " ms=" + (System.currentTimeMillis() - t0));
    } finally {
      emu.dispose();
    }
  }
}

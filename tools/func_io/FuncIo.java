// FuncIo.java -- the emulator of tools/func_io (input/output differential of single function
// calls). Runs cases from one snapshot's guest RAM in Ghidra's EmulatorHelper; a case is a
// sequence of buffer writes and calls that starts from the snapshot's state, and is undone
// afterwards (every byte written, by the case or by the run, is restored), so cases are
// independent. It knows nothing about symbols or about which executable the RAM came from:
// tools/func_io/func_io.py resolves every name to a linear address and names the recorded bytes
// afterwards. Read-only on the program, which only supplies the language (x86:LE:32:watcom).
//
// Buffers live at or beyond the RAM size (zero unless written). Per call the case records the
// status, EAX, the callee-saved EBX / ESI / EDI / EBP (set to distinct values before every call),
// the ESP change from entry to the return, the instruction count and the FNV-1a hash of every
// hash region; per case, every byte written inside the RAM outside the norecord ranges (final
// values), every live-in byte read there (read before the case wrote it: the value read), the
// reads of buffer bytes the case did not provide (not written by it, not inside an input
// range), the bytes written past the RAM outside every hash region (nothing else would show
// them), every OUT in the order executed (port, operand size, value), and the peeked regions
// after the last call.
// An OUT does nothing else: no device is behind the emulator, and what the function sent is its
// output. An INT or IN instruction stops the case (status swi / io): there is nothing to answer
// it; so does any call that is not ok.
// INT n / INT3 / INTO (CD / CC / CE after any prefixes) are recognised before they run, as in
// tools/timing/CallCount.java: Ghidra's emulator faults on them instead of reaching the swi hook.
//
// args: <job.txt>
// Job file, one directive per line (numbers hex unless noted):
//   ram PATH                gzip-compressed guest RAM (byte i = linear address i)
//   out PATH                output TSV
//   esp ADDR                ESP at every call's entry; [ESP] = return sentinel, [ESP+4..] = args
//   maxsteps N              (decimal) instruction budget per call
//   norecord LO HI          [LO,HI) is not recorded (the stack, the code object); repeatable
//   case NAME               starts a case; the directives below belong to it
//   input ADDR LEN          [ADDR,ADDR+LEN) is provided input as it stands (a zeroed buffer)
//   hash ADDR LEN           a buffer hashed after every call (at or beyond the RAM: zero where
//                           the case did not write); see contentHash
//   load ADDR PATH          the bytes of file PATH written at ADDR (provided input)
//   call ENTRY ARGS         a call: ARGS = comma-separated 32-bit values, or '-'
//   peek ADDR LEN LABEL     read after the case's last call
// load and call run in the order written.
// Output lines (tab-separated):
//   K name
//   C name i status eax ebx esi edi ebp espdelta steps hashes   one per call executed;
//                           hashes ','-joined in hash order, '-' when none
//   W name stretches        RAM bytes written (final values), ADDR:HEX ';'-joined
//   R name stretches        RAM live-in bytes (the values read)
//   P name count first      buffer bytes read that the case did not provide (first address)
//   X name count first      bytes the calls wrote past the RAM outside every hash region: how
//                           many addresses, and the one written first
//   O name outs             every OUT of the case in order, PORT:SIZE:VALUE (hex; SIZE in bytes)
//                           ';'-joined, '-' when none
//   G name label hex        a peek
// status: ok | maxsteps@PC | swi@PC | io@PC | fault@PC:message | error@PC:message.
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.emulator.MemoryAccessFilter;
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

public class FuncIo extends GhidraScript {
  static final long SENTINEL = 0xFFFFFFF0L;
  static final String[] SAVED = {"EBX", "ESI", "EDI", "EBP"};
  static final long[] SAVED_IN = {0x11111111L, 0x22222222L, 0x33333333L, 0x44444444L};

  AddressSpace sp;
  byte[] ram;
  List<long[]> noRecord = new ArrayList<>();
  boolean recording = false;
  // per case: every address written (by load or by the run) -- restored afterwards
  HashSet<Long> touched = new HashSet<>();
  TreeMap<Long, Byte> written = new TreeMap<>(), liveIn = new TreeMap<>();
  List<long[]> inputs = new ArrayList<>(), hashes = new ArrayList<>();
  long pastCount = 0, pastFirst = -1;
  // addresses past the RAM and outside every hash region a call wrote, in the order written
  LinkedHashSet<Long> stray = new LinkedHashSet<>();
  List<String> outs = new ArrayList<>();

  boolean recorded(long a) {
    for (long[] r : noRecord) if (a >= r[0] && a < r[1]) return false;
    return true;
  }

  static boolean inside(List<long[]> ranges, long a) {
    for (long[] r : ranges) if (a >= r[0] && a < r[0] + r[1]) return true;
    return false;
  }

  class Recorder extends MemoryAccessFilter {
    protected void processRead(AddressSpace spc, long off, int size, byte[] values) {
      if (!recording || !spc.equals(sp)) return;
      for (int i = 0; i < size; i++) {
        long x = off + i;
        if (x >= ram.length) {
          if (!touched.contains(x) && !inside(inputs, x)) {
            if (pastCount++ == 0) pastFirst = x;
          }
        } else if (recorded(x) && !touched.contains(x) && !liveIn.containsKey(x)) {
          liveIn.put(x, values[i]);
        }
      }
    }
    protected void processWrite(AddressSpace spc, long off, int size, byte[] values) {
      if (!recording || !spc.equals(sp)) return;
      for (int i = 0; i < size; i++) {
        long x = off + i;
        touched.add(x);
        if (x >= ram.length) {
          if (!inside(hashes, x)) stray.add(x);
        } else if (recorded(x)) written.put(x, values[i]);
      }
    }
  }

  static String stretches(TreeMap<Long, Byte> m) {
    StringBuilder sb = new StringBuilder();
    long next = -1;
    for (Map.Entry<Long, Byte> e : m.entrySet()) {
      if (e.getKey() != next) {
        if (sb.length() > 0) sb.append(';');
        sb.append(Long.toHexString(e.getKey())).append(':');
      }
      sb.append(String.format("%02X", e.getValue() & 0xff));
      next = e.getKey() + 1;
    }
    return sb.toString();
  }

  /** FNV-1a over (offset as 4 bytes little-endian, value) of every nonzero byte of the region, in
   *  address order. A hash region is a buffer, zero where the case did not write, so only the
   *  touched bytes are read; equal hashes mean equal contents (up to collisions). */
  String contentHash(EmulatorHelper emu, long lo, long len) {
    if (lo < ram.length) throw new IllegalArgumentException("hash region inside the RAM: " + Long.toHexString(lo));
    List<Long> xs = new ArrayList<>();
    for (long x : touched) if (x >= lo && x < lo + len) xs.add(x);
    Collections.sort(xs);
    long h = 0xcbf29ce484222325L;
    for (int i = 0; i < xs.size(); ) {
      int j = i;
      while (j + 1 < xs.size() && xs.get(j + 1) == xs.get(j) + 1) j++;
      byte[] d = emu.readMemory(sp.getAddress(xs.get(i)), j - i + 1);
      for (int k = 0; k < d.length; k++) {
        if (d[k] == 0) continue;
        long off = xs.get(i) + k - lo;
        for (int q = 0; q < 4; q++) { h ^= (off >> (8 * q)) & 0xff; h *= 0x100000001b3L; }
        h ^= (d[k] & 0xff);
        h *= 0x100000001b3L;
      }
      i = j + 1;
    }
    return String.format("%016x", h);
  }

  byte initial(long a) { return a < ram.length ? ram[(int) a] : 0; }

  static final Set<Integer> PREFIX = new HashSet<>(Arrays.asList(
      0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65, 0x66, 0x67, 0xF0, 0xF2, 0xF3));

  static boolean isInterrupt(EmulatorHelper emu, AddressSpace sp, long pc) {
    for (byte x : emu.readMemory(sp.getAddress(pc), 15)) {
      int v = x & 0xff;
      if (PREFIX.contains(v)) continue;
      return v == 0xCD || v == 0xCC || v == 0xCE;
    }
    return false;
  }

  /** Writes the snapshot's value back over every touched byte, one run of addresses at a time. */
  void restore(EmulatorHelper emu) {
    long[] xs = new long[touched.size()];
    int n = 0;
    for (long x : touched) xs[n++] = x;
    Arrays.sort(xs);
    for (int i = 0; i < n; ) {
      int j = i;
      while (j + 1 < n && xs[j + 1] == xs[j] + 1) j++;
      byte[] d = new byte[j - i + 1];
      for (int k = 0; k < d.length; k++) d[k] = initial(xs[i] + k);
      emu.writeMemory(sp.getAddress(xs[i]), d);
      i = j + 1;
    }
  }

  static class Case {
    String name;
    List<long[]> inputs = new ArrayList<>(), hashes = new ArrayList<>();
    List<String[]> steps = new ArrayList<>();       // {"load", addr, path} / {"call", entry, args}
    List<String[]> peeks = new ArrayList<>();       // {addr, len, label}
  }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 1) throw new IllegalArgumentException("usage: FuncIo <job.txt>");
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    String ramPath = null, outPath = null;
    long esp0 = -1;
    int maxSteps = -1;
    List<Case> cases = new ArrayList<>();
    Case cur = null;
    for (String line : Files.readAllLines(Paths.get(a[0]), StandardCharsets.UTF_8)) {
      if (line.isEmpty()) continue;
      String[] f = line.split(" ");
      if (f[0].equals("ram")) { ramPath = f[1]; continue; }
      if (f[0].equals("out")) { outPath = f[1]; continue; }
      if (f[0].equals("esp")) { esp0 = Long.parseLong(f[1], 16); continue; }
      if (f[0].equals("maxsteps")) { maxSteps = Integer.parseInt(f[1]); continue; }
      if (f[0].equals("norecord")) { noRecord.add(new long[]{Long.parseLong(f[1], 16), Long.parseLong(f[2], 16)}); continue; }
      if (f[0].equals("case")) { cur = new Case(); cur.name = f[1]; cases.add(cur); continue; }
      if (cur == null) throw new IllegalArgumentException("directive before the first case: " + line);
      switch (f[0]) {
        case "input": cur.inputs.add(new long[]{Long.parseLong(f[1], 16), Long.parseLong(f[2], 16)}); break;
        case "hash": cur.hashes.add(new long[]{Long.parseLong(f[1], 16), Long.parseLong(f[2], 16)}); break;
        case "load": case "call":
          if (f.length != 3) throw new IllegalArgumentException("bad directive: " + line);
          cur.steps.add(f);
          break;
        case "peek":
          if (f.length != 4) throw new IllegalArgumentException("bad directive: " + line);
          cur.peeks.add(new String[]{f[1], f[2], f[3]});
          break;
        default: throw new IllegalArgumentException("unknown job directive: " + line);
      }
    }
    if (ramPath == null || outPath == null || esp0 < 0 || maxSteps < 0)
      throw new IllegalArgumentException("job needs ram, out, esp and maxsteps");

    try (InputStream in = new GZIPInputStream(Files.newInputStream(Paths.get(ramPath)))) {
      ByteArrayOutputStream bo = new ByteArrayOutputStream(1 << 24);
      byte[] buf = new byte[1 << 16];
      for (int n; (n = in.read(buf)) > 0; ) bo.write(buf, 0, n);
      ram = bo.toByteArray();
    }
    Map<String, byte[]> files = new HashMap<>();
    EmulatorHelper emu = new EmulatorHelper(currentProgram);
    StringBuilder sb = new StringBuilder();
    try {
      for (int off = 0; off < ram.length; off += 0x10000)
        emu.writeMemory(sp.getAddress(off), Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
      final String[] stop = new String[1];
      // a memory-operand XCHG (the CRT's __CHK) carries LOCK / UNLOCK markers
      for (String op : new String[]{"LOCK", "UNLOCK"})
        emu.registerCallOtherCallback(op, new BreakCallBack() {
          public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { return true; }
        });
      // no device or DOS behind the emulator: nothing can answer an IN or an INT, the case stops
      for (String op : new String[]{"in", "swi"}) {
        final String kind = op.equals("swi") ? "swi" : "io";
        emu.registerCallOtherCallback(op, new BreakCallBack() {
          public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { stop[0] = kind; return true; }
        });
      }
      // an OUT needs no answer: out(port, value) is recorded and the run goes on
      final ghidra.pcode.memstate.MemoryState mem = emu.getEmulator().getMemState();
      emu.registerCallOtherCallback("out", new BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) {
          if (o.getNumInputs() != 3) { stop[0] = "io"; return true; }
          ghidra.program.model.pcode.Varnode port = o.getInput(1), val = o.getInput(2);
          long p = port.isConstant() ? port.getOffset() : mem.getValue(port);
          long v = val.isConstant() ? val.getOffset() : mem.getValue(val);
          long mask = val.getSize() >= 8 ? -1L : (1L << (8 * val.getSize())) - 1;
          outs.add(Long.toHexString(p & 0xffff) + ":" + val.getSize() + ":" + Long.toHexString(v & mask));
          return true;
        }
      });
      emu.getEmulator().addMemoryAccessFilter(new Recorder());
      Map<Long, Boolean> intCache = new HashMap<>();
      long t0 = System.currentTimeMillis();
      int done = 0;
      for (Case c : cases) {
        touched.clear();
        written.clear();
        liveIn.clear();
        stray.clear();
        inputs = c.inputs;
        hashes = c.hashes;
        pastCount = 0;
        pastFirst = -1;
        outs.clear();
        sb.append("K\t").append(c.name).append('\n');
        int ci = 0;
        for (String[] s : c.steps) {
          if (s[0].equals("load")) {
            long at = Long.parseLong(s[1], 16);
            byte[] d = files.computeIfAbsent(s[2], p -> {
              try { return Files.readAllBytes(Paths.get(p)); } catch (Exception e) { throw new RuntimeException(e); }
            });
            emu.writeMemory(sp.getAddress(at), d);
            for (int k = 0; k < d.length; k++) touched.add(at + k);
            continue;
          }
          long entry = Long.parseLong(s[1], 16);
          String[] av = s[2].equals("-") ? new String[0] : s[2].split(",");
          byte[] fr = new byte[4 + 4 * av.length];
          for (int i = 0; i <= av.length; i++) {
            long v = i == 0 ? SENTINEL : Long.parseLong(av[i - 1], 16);
            for (int k = 0; k < 4; k++) fr[4 * i + k] = (byte) (v >> (8 * k));
          }
          emu.writeMemory(sp.getAddress(esp0), fr);
          for (int k = 0; k < fr.length; k++) touched.add(esp0 + k);
          for (String r : new String[]{"EAX", "ECX", "EDX"}) emu.writeRegister(r, 0);
          for (int i = 0; i < SAVED.length; i++) emu.writeRegister(SAVED[i], SAVED_IN[i]);
          emu.writeRegister("DF", 0);
          emu.writeRegister("ESP", esp0);
          emu.writeRegister(emu.getPCRegister(), entry);
          stop[0] = null;
          String status = "ok";
          long steps = 0;
          recording = true;
          try {
            while (true) {
              long pc = emu.getExecutionAddress().getOffset();
              if (pc == SENTINEL) break;
              if (steps >= maxSteps) { status = "maxsteps@" + Long.toHexString(pc); break; }
              recording = false;
              boolean isInt = intCache.computeIfAbsent(pc, x -> isInterrupt(emu, sp, x));
              recording = true;
              if (isInt) { status = "swi@" + Long.toHexString(pc); break; }
              if (!emu.step(monitor)) {
                status = "fault@" + Long.toHexString(pc) + ":" + String.valueOf(emu.getLastError()).replaceAll("\\s+", " ");
                break;
              }
              steps++;
              if (stop[0] != null) { status = stop[0] + "@" + Long.toHexString(pc); break; }
            }
          } catch (Exception e) {
            status = "error@" + Long.toHexString(emu.getExecutionAddress().getOffset()) + ":"
                + String.valueOf(e.getMessage()).replaceAll("\\s+", " ");
          }
          recording = false;
          sb.append("C\t").append(c.name).append('\t').append(ci++).append('\t').append(status)
            .append('\t').append(Long.toHexString(emu.readRegister("EAX").longValue()));
          for (String r : SAVED) sb.append('\t').append(Long.toHexString(emu.readRegister(r).longValue()));
          sb.append('\t').append(emu.readRegister("ESP").longValue() - esp0).append('\t').append(steps).append('\t');
          List<String> hs = new ArrayList<>();
          for (long[] h : c.hashes) hs.add(contentHash(emu, h[0], h[1]));
          sb.append(hs.isEmpty() ? "-" : String.join(",", hs)).append('\n');
          if (!status.equals("ok")) break;
        }
        sb.append("W\t").append(c.name).append('\t').append(stretches(written)).append('\n');
        sb.append("R\t").append(c.name).append('\t').append(stretches(liveIn)).append('\n');
        sb.append("P\t").append(c.name).append('\t').append(pastCount).append('\t')
          .append(pastFirst < 0 ? "-" : Long.toHexString(pastFirst)).append('\n');
        sb.append("X\t").append(c.name).append('\t').append(stray.size()).append('\t')
          .append(stray.isEmpty() ? "-" : Long.toHexString(stray.iterator().next())).append('\n');
        sb.append("O\t").append(c.name).append('\t').append(outs.isEmpty() ? "-" : String.join(";", outs)).append('\n');
        for (String[] p : c.peeks) {
          byte[] d = emu.readMemory(sp.getAddress(Long.parseLong(p[0], 16)), Integer.parseInt(p[1], 16));
          StringBuilder h = new StringBuilder();
          for (byte b : d) h.append(String.format("%02x", b & 0xff));
          sb.append("G\t").append(c.name).append('\t').append(p[2]).append('\t').append(h).append('\n');
        }
        restore(emu);
        done++;
      }
      Files.write(Paths.get(outPath), sb.toString().getBytes(StandardCharsets.UTF_8));
      println("FuncIo cases=" + done + " ms=" + (System.currentTimeMillis() - t0));
    } finally {
      emu.dispose();
    }
  }
}

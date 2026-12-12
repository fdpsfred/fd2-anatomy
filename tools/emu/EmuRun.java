// EmuRun.java -- the emulator of tools/emu (function-level emulation differential). Runs one
// function many times from one snapshot's guest RAM in Ghidra's EmulatorHelper and records, per
// run, every byte written and every live-in byte read. It knows nothing about symbols or about
// which side (original or rebuild) the RAM came from: tools/emu/emu.py resolves every name to a
// linear address and classifies the recorded bytes afterwards. Read-only on the program.
//
// The program only supplies the language (x86:LE:32:watcom): the whole guest RAM is written into
// the emulator first, so every instruction and every byte the run touches inside RAM comes from
// the snapshot. Addresses at or beyond the RAM size start as zero (test-supplied buffers).
//
// args: <job.txt>
// Job file, one directive per line (numbers hex):
//   ram PATH              gzip-compressed guest RAM (byte i = linear address i)
//   out PATH              output TSV
//   entry ADDR            linear entry address
//   esp ADDR              ESP at entry; [ESP] = return sentinel, [ESP+4..] = the run's args
//   maxsteps N            (decimal) instruction budget per run
//   norecord LO HI        [LO,HI) is not recorded (the stack, the code object); repeatable
//   common ADDR BYTES     written before every run (BYTES = hex string); repeatable
//   run KEY ARGS          a run: ARGS = comma-separated 32-bit values, or '-'
//   w ADDR BYTES          written before the run above it (after the common writes)
//   stub ADDR POP IDX KIND a call that reaches ADDR is not executed: it returns to its caller
//                         at once, also popping POP bytes of arguments (a callee that ends in
//                         RET POP). IDX (decimal) is the stub's number in the call trace. KIND:
//                           plain      EAX is left as it is
//                           eax=VALUE  EAX = VALUE
//                           alloc      EAX = a new block of the arena, [ESP+4] bytes, all zero
//                           dat=SIZE   EAX = a new block of the arena holding resource [ESP+12]
//                                      of the DAT file named by the string at [ESP+4], read as
//                                      fd2_load_dat_resource reads it (the two u32 at
//                                      index*4+6 are where it starts and ends); the resource's
//                                      size is written as a dword to linear address SIZE, a
//                                      write the run records
//   arena ADDR            where the blocks of alloc and dat stubs go, 16-byte aligned, one after
//                         another from ADDR in every run (needed by those stubs)
//   dat NAME PATH         the DAT file a dat stub loads for the name NAME (upper case)
// Output, one line per run: KEY status eax steps W R T, where W / R are ';'-separated
// ADDR:BYTES stretches of consecutive bytes, W the final value of every byte written (even when
// equal to the initial value), R every byte read before this run wrote it (the value read), and
// T the stubbed calls in order: ','-separated IDX or IDX*COUNT for consecutive calls of one stub.
// Bytes a dat stub puts in its block are not in W (the run reads them as live-in).
// status: ok | maxsteps@PC | fault@PC:message | error@PC:message.
// Every byte a run writes, and every byte written before it, is restored afterwards, so runs are
// independent.
import ghidra.app.emulator.EmulatorHelper;
import ghidra.app.emulator.MemoryAccessFilter;
import ghidra.app.script.GhidraScript;
import ghidra.pcode.emulate.BreakCallBack;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSpace;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.zip.GZIPInputStream;

public class EmuRun extends GhidraScript {
  static final long SENTINEL = 0xFFFFFFF0L;
  static final long ARENA_SIZE = 0x4000000L;      // the most one run may allocate

  static class Stub { int pop, idx; String kind; long value; }

  AddressSpace sp;
  byte[] ram;
  List<long[]> noRecord = new ArrayList<>();
  boolean recording = false;
  TreeMap<Long, Byte> written = new TreeMap<>(), liveIn = new TreeMap<>();

  boolean recorded(long a) {
    for (long[] r : noRecord) if (a >= r[0] && a < r[1]) return false;
    return true;
  }

  class Recorder extends MemoryAccessFilter {
    protected void processRead(AddressSpace spc, long off, int size, byte[] values) {
      if (!recording || !spc.equals(sp)) return;
      for (int i = 0; i < size; i++) {
        long x = off + i;
        if (recorded(x) && !written.containsKey(x) && !liveIn.containsKey(x)) liveIn.put(x, values[i]);
      }
    }
    protected void processWrite(AddressSpace spc, long off, int size, byte[] values) {
      if (!recording || !spc.equals(sp)) return;
      for (int i = 0; i < size; i++) if (recorded(off + i)) written.put(off + i, values[i]);
    }
  }

  static byte[] hex(String h) {
    if (h.length() % 2 != 0) throw new IllegalArgumentException("odd hex string " + h);
    byte[] b = new byte[h.length() / 2];
    for (int i = 0; i < b.length; i++) b[i] = (byte) Integer.parseInt(h.substring(2 * i, 2 * i + 2), 16);
    return b;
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

  byte initial(long a) { return a < ram.length ? ram[(int) a] : 0; }

  static long le32(byte[] b, int at) {
    return (b[at] & 0xffL) | (b[at + 1] & 0xffL) << 8 | (b[at + 2] & 0xffL) << 16 | (b[at + 3] & 0xffL) << 24;
  }

  static byte[] resource(byte[] d, long index, String name) {
    if (index < 0 || index * 4 + 14 > d.length)
      throw new IllegalStateException(name + " has no offset-table entry " + index);
    long start = le32(d, (int) index * 4 + 6), end = le32(d, (int) index * 4 + 10);
    if (start > end || end > d.length)
      throw new IllegalStateException(name + " resource " + index + ": offsets outside the file");
    return java.util.Arrays.copyOfRange(d, (int) start, (int) end);
  }

  static String trace(List<Integer> calls) {
    StringBuilder sb = new StringBuilder();
    for (int i = 0; i < calls.size(); ) {
      int j = i;
      while (j < calls.size() && calls.get(j).equals(calls.get(i))) j++;
      if (sb.length() > 0) sb.append(',');
      sb.append(calls.get(i));
      if (j - i > 1) sb.append('*').append(j - i);
      i = j;
    }
    return sb.toString();
  }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 1) throw new IllegalArgumentException("usage: EmuRun <job.txt>");
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    String ramPath = null, outPath = null;
    long entry = -1, esp = -1, arena = -1;
    Map<Long, Stub> stubs = new java.util.HashMap<>();
    Map<String, byte[]> dats = new java.util.HashMap<>();
    int maxSteps = -1;
    List<long[]> commonAt = new ArrayList<>();
    List<byte[]> commonVal = new ArrayList<>();
    List<String> keys = new ArrayList<>();
    List<long[]> args = new ArrayList<>();
    List<List<long[]>> wAt = new ArrayList<>();
    List<List<byte[]>> wVal = new ArrayList<>();
    for (String line : Files.readAllLines(Paths.get(a[0]), StandardCharsets.UTF_8)) {
      if (line.isEmpty()) continue;
      String[] f = line.split(" ");
      switch (f[0]) {
        case "ram": ramPath = f[1]; break;
        case "out": outPath = f[1]; break;
        case "entry": entry = Long.parseLong(f[1], 16); break;
        case "esp": esp = Long.parseLong(f[1], 16); break;
        case "maxsteps": maxSteps = Integer.parseInt(f[1]); break;
        case "norecord": noRecord.add(new long[]{Long.parseLong(f[1], 16), Long.parseLong(f[2], 16)}); break;
        case "common": commonAt.add(new long[]{Long.parseLong(f[1], 16)}); commonVal.add(hex(f[2])); break;
        case "run": {
          keys.add(f[1]);
          long[] v = new long[0];
          if (!f[2].equals("-")) {
            String[] p = f[2].split(",");
            v = new long[p.length];
            for (int i = 0; i < p.length; i++) v[i] = Long.parseLong(p[i], 16);
          }
          args.add(v);
          wAt.add(new ArrayList<>());
          wVal.add(new ArrayList<>());
          break;
        }
        case "stub": {
          Stub s = new Stub();
          s.pop = Integer.parseInt(f[2], 16);
          s.idx = Integer.parseInt(f[3]);
          String[] kv = f[4].split("=", 2);
          s.kind = kv[0];
          if (kv.length == 2) s.value = Long.parseLong(kv[1], 16);
          boolean valued = s.kind.equals("eax") || s.kind.equals("dat");
          if (!(valued || s.kind.equals("plain") || s.kind.equals("alloc")) || valued != (kv.length == 2))
            throw new IllegalArgumentException("bad stub: " + line);
          if (stubs.put(Long.parseLong(f[1], 16), s) != null)
            throw new IllegalArgumentException("stubbed twice: " + line);
          break;
        }
        case "arena": arena = Long.parseLong(f[1], 16); break;
        case "dat": dats.put(f[1], Files.readAllBytes(Paths.get(line.split(" ", 3)[2]))); break;
        case "w":
          if (keys.isEmpty()) throw new IllegalArgumentException("w before the first run");
          wAt.get(keys.size() - 1).add(new long[]{Long.parseLong(f[1], 16)});
          wVal.get(keys.size() - 1).add(hex(f[2]));
          break;
        default: throw new IllegalArgumentException("unknown job directive: " + line);
      }
    }
    if (ramPath == null || outPath == null || entry < 0 || esp < 0 || maxSteps < 0)
      throw new IllegalArgumentException("job needs ram, out, entry, esp and maxsteps");
    for (Stub s : stubs.values())
      if ((s.kind.equals("alloc") || s.kind.equals("dat")) && arena < 0)
        throw new IllegalArgumentException("alloc and dat stubs need an arena");

    try (InputStream in = new GZIPInputStream(Files.newInputStream(Paths.get(ramPath)))) {
      ByteArrayOutputStream bo = new ByteArrayOutputStream(1 << 24);
      byte[] buf = new byte[1 << 16];
      for (int n; (n = in.read(buf)) > 0; ) bo.write(buf, 0, n);
      ram = bo.toByteArray();
    }
    EmulatorHelper emu = new EmulatorHelper(currentProgram);
    try {
      for (int off = 0; off < ram.length; off += 0x10000)
        emu.writeMemory(sp.getAddress(off), java.util.Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
      // a memory-operand XCHG (the CRT's __CHK) carries LOCK / UNLOCK markers: no effect when
      // nothing runs concurrently
      for (String op : new String[]{"LOCK", "UNLOCK"})
        emu.registerCallOtherCallback(op, new BreakCallBack() {
          public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { return true; }
        });
      emu.getEmulator().addMemoryAccessFilter(new Recorder());
      emu.setBreakpoint(sp.getAddress(SENTINEL));

      StringBuilder sb = new StringBuilder();
      long t0 = System.currentTimeMillis();
      for (int r = 0; r < keys.size(); r++) {
        written.clear();
        liveIn.clear();
        List<Long> touched = new ArrayList<>();
        List<long[]> at = new ArrayList<>(commonAt);
        at.addAll(wAt.get(r));
        List<byte[]> val = new ArrayList<>(commonVal);
        val.addAll(wVal.get(r));
        for (int i = 0; i < at.size(); i++) {
          emu.writeMemory(sp.getAddress(at.get(i)[0]), val.get(i));
          for (int k = 0; k < val.get(i).length; k++) touched.add(at.get(i)[0] + k);
        }
        long[] argv = args.get(r);
        byte[] fr = new byte[4 + 4 * argv.length];
        for (int i = 0; i <= argv.length; i++) {
          long v = i == 0 ? SENTINEL : argv[i - 1];
          for (int k = 0; k < 4; k++) fr[4 * i + k] = (byte) (v >> (8 * k));
        }
        emu.writeMemory(sp.getAddress(esp), fr);
        for (int k = 0; k < fr.length; k++) touched.add(esp + k);
        for (String reg : new String[]{"EAX", "EBX", "ECX", "EDX", "ESI", "EDI", "EBP"}) emu.writeRegister(reg, 0);
        emu.writeRegister("DF", 0);
        emu.writeRegister("ESP", esp);
        emu.writeRegister(emu.getPCRegister(), entry);
        String status = "ok";
        int steps = 0;
        long used = 0;                              // of the arena, in this run
        List<Integer> calls = new ArrayList<>();
        List<long[]> loaded = new ArrayList<>();    // (address, length) of what dat stubs wrote
        recording = true;
        try {
          while (true) {
            long pc = emu.getExecutionAddress().getOffset();
            if (pc == SENTINEL) break;
            Stub s = stubs.get(pc);
            if (s != null) {
              recording = false;                    // the stub's own reads and writes
              long sp0 = emu.readRegister("ESP").longValue();
              long ret = le32(emu.readMemory(sp.getAddress(sp0), 4), 0);
              if (s.kind.equals("eax")) emu.writeRegister("EAX", s.value);
              if (s.kind.equals("alloc") || s.kind.equals("dat")) {
                byte[] data = null;
                long size = le32(emu.readMemory(sp.getAddress(sp0 + 4), 4), 0);
                if (s.kind.equals("dat")) {
                  long nameAt = size, index = le32(emu.readMemory(sp.getAddress(sp0 + 12), 4), 0);
                  StringBuilder nm = new StringBuilder();
                  for (byte c; nm.length() < 64 && (c = emu.readMemory(sp.getAddress(nameAt + nm.length()), 1)[0]) != 0; )
                    nm.append((char) (c & 0xff));
                  String name = nm.toString().toUpperCase();
                  if (!dats.containsKey(name)) throw new IllegalStateException("no DAT file for '" + name + "'");
                  data = resource(dats.get(name), index, name);
                  size = data.length;
                }
                long block = arena + used;
                used += Math.max(16, (size + 15) & ~15L);
                if (used > ARENA_SIZE) throw new IllegalStateException("the arena is full");
                if (data != null) {
                  if (data.length > 0) {
                    emu.writeMemory(sp.getAddress(block), data);
                    loaded.add(new long[]{block, data.length});
                  }
                  byte[] sz = new byte[4];
                  for (int k = 0; k < 4; k++) {
                    sz[k] = (byte) (size >> (8 * k));
                    if (recorded(s.value + k)) written.put(s.value + k, sz[k]);
                  }
                  emu.writeMemory(sp.getAddress(s.value), sz);
                  for (int k = 0; k < 4; k++) touched.add(s.value + k);
                }
                emu.writeRegister("EAX", block);
              }
              emu.writeRegister("ESP", sp0 + 4 + s.pop);
              emu.writeRegister(emu.getPCRegister(), ret);
              calls.add(s.idx);
              recording = true;
              continue;
            }
            if (steps >= maxSteps) { status = "maxsteps@" + Long.toHexString(pc); break; }
            if (!emu.step(monitor)) {
              status = "fault@" + Long.toHexString(pc) + ":" + String.valueOf(emu.getLastError()).replaceAll("\\s+", " ");
              break;
            }
            steps++;
          }
        } catch (Exception e) {
          status = "error@" + Long.toHexString(emu.getExecutionAddress().getOffset()) + ":"
              + String.valueOf(e.getMessage()).replaceAll("\\s+", " ");
        }
        recording = false;
        long eax = emu.readRegister("EAX").longValue();
        sb.append(keys.get(r)).append('\t').append(status).append('\t').append(Long.toHexString(eax))
          .append('\t').append(steps).append('\t').append(stretches(written)).append('\t').append(stretches(liveIn))
          .append('\t').append(trace(calls)).append('\n');
        touched.addAll(written.keySet());
        for (long x : touched) emu.writeMemory(sp.getAddress(x), new byte[]{initial(x)});
        for (long[] b : loaded) emu.writeMemory(sp.getAddress(b[0]), new byte[(int) b[1]]);
      }
      Files.write(Paths.get(outPath), sb.toString().getBytes(StandardCharsets.UTF_8));
      println("EmuRun runs=" + keys.size() + " ms=" + (System.currentTimeMillis() - t0));
    } finally {
      emu.dispose();
    }
  }
}

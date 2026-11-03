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
// Output, one line per run: KEY status eax steps W R, where W / R are ';'-separated
// ADDR:BYTES stretches of consecutive bytes, W the final value of every byte written (even when
// equal to the initial value), R every byte read before this run wrote it (the value read).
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

  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 1) throw new IllegalArgumentException("usage: EmuRun <job.txt>");
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    String ramPath = null, outPath = null;
    long entry = -1, esp = -1;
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
        recording = true;
        try {
          while (true) {
            long pc = emu.getExecutionAddress().getOffset();
            if (pc == SENTINEL) break;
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
          .append('\t').append(steps).append('\t').append(stretches(written)).append('\t').append(stretches(liveIn)).append('\n');
        touched.addAll(written.keySet());
        for (long x : touched) emu.writeMemory(sp.getAddress(x), new byte[]{initial(x)});
      }
      Files.write(Paths.get(outPath), sb.toString().getBytes(StandardCharsets.UTF_8));
      println("EmuRun runs=" + keys.size() + " ms=" + (System.currentTimeMillis() - t0));
    } finally {
      emu.dispose();
    }
  }
}

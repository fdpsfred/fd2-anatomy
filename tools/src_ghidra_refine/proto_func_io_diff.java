// PROTOTYPE (src-ghidra-refine 20): run single calls of named functions in the CURRENT program
// from a proto_snapmap.py snapshot, with the SAME input bytes placed at the SAME linear
// addresses on every executable, and record their functional output -- so the portable-C and
// inline-asm versions of a hand-assembly function can be compared with the original. Evidence
// only; proto_func_io_cmp.py compares two outputs.
//
// Cases file (one case per line, TAB separated; produced by proto_func_io_cases.py):
//   name  function  args(hex,comma)  copies  outputs  globals
//   copies : ';' list of  ADDR:FILE   -- raw bytes written at linear ADDR before the call
//            (taken from one side's snapshot, so every executable sees identical input)
//   outputs: ';' list of  ADDR:LEN    -- linear regions hashed after the call
//   globals: ';' list of  SYMBOL:LEN  -- data symbols (looked up by name, moved to runtime)
//            read after the call, printed as hex
// Each case starts from a fresh copy of the snapshot RAM; the call is cdecl from a sentinel
// return address. Recorded: status, EAX, the callee-saved EBX/ESI/EDI/EBP before -> after,
// ESP delta, every output hash, every global's bytes, and the instruction count.
// args: <snap prefix> <cases.tsv> <out.tsv>
import ghidra.app.script.GhidraScript;
import ghidra.app.emulator.EmulatorHelper;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

public class ProtoFuncIoDiff extends GhidraScript {
  long[][] objs;
  AddressSpace sp;

  long rt(long a) {
    for (long[] o : objs) if (a >= o[0] && a < o[0] + o[1]) return o[2] + (a - o[0]);
    throw new RuntimeException("not in an object: " + Long.toHexString(a));
  }
  long sym(String names) {
    for (String name : names.split("[|]")) for (String n : new String[]{name, "_" + name}) {
      List<Symbol> l = currentProgram.getSymbolTable().getGlobalSymbols(n);
      if (!l.isEmpty()) return l.get(0).getAddress().getOffset();
    }
    throw new RuntimeException("symbol not found: " + names);
  }
  static long u32(byte[] b, int o) { return (b[o] & 0xffL) | (b[o + 1] & 0xffL) << 8 | (b[o + 2] & 0xffL) << 16 | (b[o + 3] & 0xffL) << 24; }
  static String fnv(byte[] d) {
    long h = 0xcbf29ce484222325L;
    for (byte b : d) { h ^= (b & 0xff); h *= 0x100000001b3L; }
    return Long.toHexString(h);
  }
  static String hex(byte[] d) { StringBuilder s = new StringBuilder(); for (byte b : d) s.append(String.format("%02x", b & 0xff)); return s.toString(); }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    String prefix = a[0];
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    String js = new String(Files.readAllBytes(Paths.get(prefix + ".layout.json")));
    Matcher om = Pattern.compile("\"static_base\":\\s*(\\d+),\\s*\"size\":\\s*(\\d+),\\s*\"runtime_base\":\\s*(\\d+)").matcher(js);
    List<long[]> ol = new ArrayList<>();
    while (om.find()) ol.add(new long[]{Long.parseLong(om.group(1)), Long.parseLong(om.group(2)), Long.parseLong(om.group(3))});
    objs = ol.toArray(new long[0][]);
    byte[] ram = Files.readAllBytes(Paths.get(prefix + ".ram"));
    long esp0 = (u32(ram, (int) rt(sym("_STACKTOP|data_crt_bootstrap_esp_at_entry"))) - 0x100) & ~0xFL;
    long sentinel = 0xFFFFFFF0L;
    StringBuilder sb = new StringBuilder();
    List<String> lines = Files.readAllLines(Paths.get(a[1]));
    int n = 0;
    for (String line : lines) {
      if (line.startsWith("#") || line.trim().isEmpty()) continue;
      String[] c = line.split("\t", -1);
      String name = c[0], fn = c[1];
      EmulatorHelper emu = new EmulatorHelper(currentProgram);
      for (int off = 0; off < ram.length; off += 0x10000)
        emu.writeMemory(sp.getAddress(off), Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
      final boolean[] swi = new boolean[1];
      for (String op : new String[]{"LOCK", "UNLOCK", "out"})
        emu.registerCallOtherCallback(op, new ghidra.pcode.emulate.BreakCallBack() {
          public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { return true; }
        });
      emu.registerCallOtherCallback("in", new ghidra.pcode.emulate.BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) {
          ghidra.program.model.pcode.Varnode v = o.getOutput();
          if (v != null) emu.getEmulator().getMemState().setValue(v, 0);
          return true;
        }
      });
      emu.registerCallOtherCallback("swi", new ghidra.pcode.emulate.BreakCallBack() {
        public boolean pcodeCallback(ghidra.pcode.pcoderaw.PcodeOpRaw o) { swi[0] = true; return true; }
      });
      if (!c[3].isEmpty()) for (String cp : c[3].split(";")) {
        int k = cp.indexOf(':');
        emu.writeMemory(sp.getAddress(Long.parseLong(cp.substring(0, k), 16)), Files.readAllBytes(Paths.get(cp.substring(k + 1))));
      }
      String[] av = c[2].isEmpty() ? new String[0] : c[2].split(",");
      byte[] fr = new byte[4 + 4 * av.length];
      long[] fv = new long[1 + av.length];
      fv[0] = sentinel;
      for (int i = 0; i < av.length; i++) fv[1 + i] = Long.parseLong(av[i], 16);
      for (int i = 0; i < fv.length; i++) for (int k = 0; k < 4; k++) fr[4 * i + k] = (byte) (fv[i] >> (8 * k));
      emu.writeMemory(sp.getAddress(esp0), fr);
      long[] pre = {0x11111111L, 0x22222222L, 0x33333333L, 0x44444444L};   // EBX ESI EDI EBP
      String[] cs = {"EBX", "ESI", "EDI", "EBP"};
      for (int i = 0; i < 4; i++) emu.writeRegister(cs[i], pre[i]);
      for (String r : new String[]{"EAX", "ECX", "EDX"}) emu.writeRegister(r, 0);
      emu.writeRegister("ESP", esp0);
      emu.writeRegister(emu.getPCRegister(), rt(sym(fn)));
      long steps = 0;
      String status = "ok";
      while (true) {
        long pc = emu.getExecutionAddress().getOffset();
        if (pc == sentinel) break;
        if (steps > 20000000L) { status = "maxsteps"; break; }
        if (!emu.step(monitor)) { status = "fault@" + Long.toHexString(pc) + ":" + emu.getLastError(); break; }
        steps++;
        if (swi[0]) { status = "swi@" + Long.toHexString(pc); break; }
      }
      StringBuilder r = new StringBuilder();
      r.append(name).append('\t').append(status).append("\tEAX=").append(Long.toHexString(emu.readRegister("EAX").longValue()));
      for (int i = 0; i < 4; i++) {
        long v = emu.readRegister(cs[i]).longValue();
        r.append('\t').append(cs[i]).append(v == pre[i] ? "=kept" : "=" + Long.toHexString(v));
      }
      r.append("\tESPdelta=").append(emu.readRegister("ESP").longValue() - esp0);
      if (!c[4].isEmpty()) for (String o : c[4].split(";")) {
        int k = o.indexOf(':');
        long ad = Long.parseLong(o.substring(0, k), 16);
        int len = Integer.parseInt(o.substring(k + 1), 16);
        r.append("\tout@").append(Long.toHexString(ad)).append('=').append(fnv(emu.readMemory(sp.getAddress(ad), len)));
      }
      if (c.length > 5 && !c[5].isEmpty()) for (String g : c[5].split(";")) {
        int k = g.indexOf(':');
        r.append('\t').append(g.substring(0, k)).append('=')
         .append(hex(emu.readMemory(sp.getAddress(rt(sym(g.substring(0, k)))), Integer.parseInt(g.substring(k + 1)))));
      }
      r.append("\tsteps=").append(steps);
      sb.append(r).append('\n');
      emu.dispose();
      n++;
      println(n + ": " + name + " " + status);
    }
    Files.write(Paths.get(a[2]), sb.toString().getBytes());
  }
}

// PROTOTYPE (src-ghidra-refine 20): count the instructions the ANI frame decoder executes for
// every frame of one ANI.DAT animation, in the CURRENT program (original FD2.LE or a rebuild),
// without running the playback loop (whose per-frame DOS reads cannot be emulated).
//
// Setup as proto_speed_emu.java: the whole guest RAM of a proto_snapmap.py snapshot is loaded
// (any snapshot of the same executable: the decoder only needs its code, its globals and the
// CRT), symbols are looked up by name and moved to runtime addresses.
// Per frame, mirroring fd2_play_ani_file_animation_sequence (src/anim/anispell.c): the target
// globals get (width 64000, dst 0xA0000, palette scratch <scratch>) as
// fd2_ani_decoder_set_target_buffer stores them, the frame's raw bytes are written at <buf>,
// and fd2_ani_decoder_decode_frame_bytes(decoded_count, buf) runs from a sentinel return.
// The frames come from ANI.DAT itself (read here; TOC entry anim*4+6 -> stream, 0xAD-byte
// header with the frame count at +0xA5, then per frame an 8-byte header [0]=raw size,
// [2]=decoded chunk count, then the raw bytes). Decoded output stays in the emulator between
// frames (delta frames build on it, as on the VGA screen).
// Counting as proto_speed_emu.java: ins (a REP string instruction once), rep (its further
// iterations), per function; after every frame an FNV-1a hash of the screen (64000 bytes at
// 0xA0000) and of the palette scratch (768 bytes), as the functional output. Evidence only.
// args: <snap prefix> <ANI.DAT path> <anim index> <buf hex> <scratch hex> <out.tsv> [maxFrames]
import ghidra.app.script.GhidraScript;
import ghidra.app.emulator.EmulatorHelper;
import ghidra.program.model.address.*;
import ghidra.program.model.symbol.*;
import ghidra.program.model.listing.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

public class ProtoAniDecodeEmu extends GhidraScript {
  long[][] objs;
  AddressSpace sp;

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
      List<Symbol> l = currentProgram.getSymbolTable().getGlobalSymbols(n);
      if (!l.isEmpty()) return l.get(0).getAddress().getOffset();
    }
    throw new RuntimeException("symbol not found: " + names);
  }
  static int u16(byte[] b, int o) { return (b[o] & 0xff) | (b[o + 1] & 0xff) << 8; }
  static long u32(byte[] b, int o) { return u16(b, o) | (long) u16(b, o + 2) << 16; }
  static String fnv(byte[] d) {
    long h = 0xcbf29ce484222325L;
    for (byte b : d) { h ^= (b & 0xff); h *= 0x100000001b3L; }
    return Long.toHexString(h);
  }
  byte[] le(long v, int n) { byte[] b = new byte[n]; for (int i = 0; i < n; i++) b[i] = (byte) (v >> (8 * i)); return b; }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    String prefix = a[0];
    byte[] ani = Files.readAllBytes(Paths.get(a[1]));
    int anim = Integer.parseInt(a[2]);
    long buf = Long.parseLong(a[3], 16), scratch = Long.parseLong(a[4], 16);
    String out = a[5];
    int maxFrames = a.length > 6 ? Integer.parseInt(a[6]) : Integer.MAX_VALUE;
    sp = currentProgram.getAddressFactory().getDefaultAddressSpace();
    FunctionManager fm = currentProgram.getFunctionManager();
    String js = new String(Files.readAllBytes(Paths.get(prefix + ".layout.json")));
    Matcher om = Pattern.compile("\"static_base\":\\s*(\\d+),\\s*\"size\":\\s*(\\d+),\\s*\"runtime_base\":\\s*(\\d+)").matcher(js);
    List<long[]> ol = new ArrayList<>();
    while (om.find()) ol.add(new long[]{Long.parseLong(om.group(1)), Long.parseLong(om.group(2)), Long.parseLong(om.group(3))});
    objs = ol.toArray(new long[0][]);
    byte[] ram = Files.readAllBytes(Paths.get(prefix + ".ram"));

    long entry = rt(sym("fd2_ani_decoder_decode_frame_bytes"));
    long gW = rt(sym("data_fd2_animation_ani_decoder_target_size"));
    long gD = rt(sym("data_fd2_animation_ani_decoder_dst_buf"));
    long gS = rt(sym("data_fd2_animation_ani_decoder_palette_buf"));
    long stackTop = u32(ram, (int) rt(sym("_STACKTOP|data_crt_bootstrap_esp_at_entry")));
    long esp0 = (stackTop - 0x100) & ~0xFL;

    EmulatorHelper emu = new EmulatorHelper(currentProgram);
    for (int off = 0; off < ram.length; off += 0x10000)
      emu.writeMemory(sp.getAddress(off), Arrays.copyOfRange(ram, off, Math.min(ram.length, off + 0x10000)));
    // same CALLOTHER handling as proto_speed_emu.java: LOCK/UNLOCK/in/out are no-ops (port
    // reads return 0), swi is recorded and ends the frame run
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
    long sentinel = 0xFFFFFFF0L;

    int toc = 6 + anim * 4;
    int pos = (int) u32(ani, toc);
    int frames = u16(ani, pos + 0xA5);
    pos += 0xAD;
    StringBuilder sb = new StringBuilder();
    sb.append("# anim=").append(anim).append(" frames=").append(frames).append('\n');
    Map<Long, String> fnCache = new HashMap<>();
    Map<Long, Boolean> repCache = new HashMap<>();
    long tIns = 0, tRep = 0;
    for (int f = 0; f < frames && f < maxFrames; f++) {
      int raw = u16(ani, pos), dec = u16(ani, pos + 2);
      byte[] data = Arrays.copyOfRange(ani, pos + 8, pos + 8 + raw);
      pos += 8 + raw;
      emu.writeMemory(sp.getAddress(gW), le(64000, 2));
      emu.writeMemory(sp.getAddress(gD), le(0xA0000, 4));
      emu.writeMemory(sp.getAddress(gS), le(scratch, 4));
      emu.writeMemory(sp.getAddress(buf), data);
      if (f == 0) {   // same starting screen / palette on every executable
        emu.writeMemory(sp.getAddress(0xA0000), new byte[64000]);
        emu.writeMemory(sp.getAddress(scratch), new byte[768]);
      }
      byte[] fr = new byte[12];
      System.arraycopy(le(sentinel, 4), 0, fr, 0, 4);
      System.arraycopy(le(dec, 4), 0, fr, 4, 4);
      System.arraycopy(le(buf, 4), 0, fr, 8, 4);
      emu.writeMemory(sp.getAddress(esp0), fr);
      emu.writeRegister("ESP", esp0);
      emu.writeRegister(emu.getPCRegister(), entry);
      TreeMap<String, long[]> per = new TreeMap<>();
      long prevPc = -1, steps = 0;
      String status = "ok";
      while (true) {
        long pc = emu.getExecutionAddress().getOffset();
        if (pc == sentinel) break;
        if (steps > 50000000L) { status = "maxsteps"; break; }
        String name = fnCache.computeIfAbsent(pc, x -> {
          long s = toStatic(x);
          Function fn = s < 0 ? null : fm.getFunctionContaining(sp.getAddress(s));
          return fn == null ? "?" + Long.toHexString(s) : fn.getName();
        });
        boolean isRep = repCache.computeIfAbsent(pc, x -> {
          long s = toStatic(x);
          Instruction in = s < 0 ? null : currentProgram.getListing().getInstructionAt(sp.getAddress(s));
          return in != null && in.toString().contains("REP");
        });
        long[] c = per.computeIfAbsent(name, k -> new long[2]);
        if (isRep && pc == prevPc) c[1]++; else c[0]++;
        prevPc = pc;
        if (!emu.step(monitor)) { status = "fault@" + Long.toHexString(pc) + ":" + emu.getLastError(); break; }
        steps++;
        if (swi[0]) { status = "swi@" + Long.toHexString(pc); break; }
      }
      long fi = 0, fr2 = 0;
      for (long[] c : per.values()) { fi += c[0]; fr2 += c[1]; }
      tIns += fi; tRep += fr2;
      // functional output after the frame: FNV-1a of the 64000-byte screen and the 768-byte
      // palette scratch the decoder wrote
      String outHash = fnv(emu.readMemory(sp.getAddress(0xA0000), 64000)) + "/" + fnv(emu.readMemory(sp.getAddress(scratch), 768));
      sb.append(String.format("# frame %d raw=%d chunks=%d ins=%d rep=%d status=%s out=%s%n", f, raw, dec, fi, fr2, status, outHash));
      for (Map.Entry<String, long[]> e : per.entrySet())
        sb.append(f).append('\t').append(e.getKey()).append('\t').append(e.getValue()[0]).append('\t').append(e.getValue()[1]).append('\n');
      if (!status.equals("ok")) break;
    }
    sb.insert(0, String.format("# total ins=%d rep=%d%n", tIns, tRep));
    Files.write(Paths.get(out), sb.toString().getBytes());
    println(String.format("frames=%d total ins=%d rep=%d -> %s", frames, tIns, tRep, out));
    emu.dispose();
  }
}

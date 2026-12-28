// FrameLoops.java -- evidence for judging timing sensitivity (tools/timing): in which loops that
// wait for the BIOS tick (or for the DOS time) a function is called. Static, on the original
// FD2.LE; read-only.
//
//   tick readers  functions with an instruction that loads from the tick address (directly, or
//                 through a register a constant tick address was copied into in the same
//                 straight-line run), or that calls INT 21h with AH = 2Ch (DOS get system time,
//                 what the Watcom CRT's delay() counts)
//   tick reach    a function that reads the tick in a loop or calls (transitively) one that does
//   loop          a strongly connected component of a function's basic-block graph with a cycle
//                 (nested loops fall into their outermost component)
//   frame loop    a loop in which some call reaches the tick, or which reads the tick itself
// A target is called in a frame loop when a call inside the loop is the target, or reaches it
// through calls. An indirect CALL through a table (CALL [reg + table], the instruction holding a
// data reference to the table) is followed to every entry of the table: the dwords from the
// table address on, as long as each is a function entry. These are candidates (a chain hop
// through one is marked "~>"); other indirect calls are not followed and their count is printed
// per frame loop so the gap stays visible.
//
// args: <tick address hex> <out.tsv> <function>[,<function>...]
// Output TSV (tab-separated):
//   R reader kind wait|read                    a tick reader (kind tick | dostime | tick+dostime); wait: in a loop
//   L target loopfn lo hi blocks unresolved reach via_target via_tick
//     loopfn: the function holding the loop; lo..hi: lowest and highest address of its blocks;
//     unresolved: indirect calls in it Ghidra did not resolve; via_target / via_tick: the
//     shortest call chain from the loop to the target / to a tick reader ('>'-joined, the loop's
//     own call site first as callee@site; "self" when the loop itself reads the tick);
//     reach: direct when some call in the loop reaches the target without entering a function
//     that owns a frame loop of its own (via_target is then such a chain), else nested (every
//     chain enters such a function, not necessarily its loop); direct rows come first
//   N target callers                           the target is in no frame loop; callers = how
//                                              many functions call it directly (0: it is only
//                                              reached by indirect calls, which are not followed)
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.block.*;
import ghidra.program.model.listing.*;
import ghidra.program.model.pcode.PcodeOp;
import ghidra.program.model.pcode.Varnode;
import ghidra.program.model.symbol.Reference;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.*;

public class FrameLoops extends GhidraScript {
  static final int TICK = 1, DOSTIME = 2;
  static final String TAB = "\t", NL = "\n";
  // DOS INT 21h function 2Ch "get system time" (public DOS interface): what the Watcom CRT's
  // delay() loops on instead of the BIOS tick
  static final long DOS_INT = 0x21, DOS_GET_TIME = 0x2C;
  long tick;
  Listing listing;
  FunctionManager fm;

  // registers (and p-code temporaries) holding the tick address, within one straight-line run of
  // instructions: the original loads the address as an immediate (MOV EAX,0x46c) and reads
  // through the register (MOVSX EAX,word ptr [EAX])
  Set<Varnode> holding = new HashSet<>();

  boolean holdsTick(Varnode v) {
    return v.isConstant() ? v.getOffset() == tick : holding.contains(v);
  }

  // does this instruction read the tick? updates `holding`; call resetFlow() where control
  // flow can enter or leave
  // the value last copied into AH as a constant in the current straight-line run (-1: unknown)
  long ah = -1;
  Varnode ahReg;

  boolean overlaps(Varnode a, Varnode b) {
    return a.getSpace() == b.getSpace() && a.getOffset() < b.getOffset() + b.getSize()
        && b.getOffset() < a.getOffset() + a.getSize();
  }

  // bit TICK: reads the BIOS tick; bit DOSTIME: asks DOS for the time
  int readsTick(Instruction in) {
    int reads = 0;
    for (PcodeOp op : in.getPcode()) {
      if (op.getOpcode() == PcodeOp.LOAD && holdsTick(op.getInput(1))) reads |= TICK;
      for (Varnode v : op.getInputs())
        if (v.isAddress() && v.getAddress().getAddressSpace().isMemorySpace()
            && v.getOffset() <= tick && tick < v.getOffset() + v.getSize()) reads |= TICK;
      // INT 21h with AH = 2Ch: DOS "get system time" (the CRT's delay() counts these)
      if (op.getOpcode() == PcodeOp.CALLOTHER && op.getNumInputs() > 1 && op.getInput(1).isConstant()
          && "swi".equals(currentProgram.getLanguage().getUserDefinedOpName((int) op.getInput(0).getOffset()))
          && op.getInput(1).getOffset() == DOS_INT && ah == DOS_GET_TIME) reads |= DOSTIME;
      Varnode o = op.getOutput();
      if (o == null) continue;
      boolean copy = op.getOpcode() == PcodeOp.COPY && holdsTick(op.getInput(0));
      holding.remove(o);
      if (copy) holding.add(o);
      if (overlaps(o, ahReg))
        ah = o.equals(ahReg) && op.getOpcode() == PcodeOp.COPY && op.getInput(0).isConstant()
            ? op.getInput(0).getOffset() : -1;
    }
    return reads;
  }

  void resetFlow() { holding.clear(); ah = -1; }

  // instructions of a function body, with resetFlow() at every flow target and after every
  // instruction that does not simply fall through
  int scanTick(Iterable<Instruction> ins) {
    int any = 0;
    for (Instruction in : ins) {
      for (Reference r : currentProgram.getReferenceManager().getReferencesTo(in.getAddress()))
        if (r.getReferenceType().isFlow()) { resetFlow(); break; }
      any |= readsTick(in);
      if (!in.getFlowType().isFallthrough() || in.getFlowType().isCall()) resetFlow();
    }
    resetFlow();
    return any;
  }

  // direct call targets of one instruction: the function entries its CALL references point to,
  // and the entry of another function a JMP goes to (a tail call, e.g. the JMP of the CRT's delay
  // entry to __delay)
  List<Function> callees(Instruction in) {
    List<Function> out = new ArrayList<>();
    boolean call = in.getFlowType().isCall(), jump = in.getFlowType().isJump();
    if (!call && !jump) return out;
    Function self = fm.getFunctionContaining(in.getAddress());
    for (Reference r : in.getReferencesFrom()) {
      if (!(call ? r.getReferenceType().isCall() : r.getReferenceType().isJump())) continue;
      Function f = fm.getFunctionAt(r.getToAddress());
      if (f != null && (call || f != self)) out.add(f);
    }
    if (call && out.isEmpty()) out.addAll(tableCallees(in));
    return out;
  }

  // An indirect CALL through a table (CALL [reg + table]): the dwords from the table address
  // the instruction references, as long as each one is a function entry (the first one that is
  // not ends the table). Candidates the table can reach, not proof of which ones are called.
  Set<Instruction> viaTable = new HashSet<>();

  List<Function> tableCallees(Instruction in) {
    List<Function> out = new ArrayList<>();
    for (Reference r : in.getReferencesFrom()) {
      if (!r.getReferenceType().isData()) continue;
      Address t = r.getToAddress();
      for (int k = 0; k < 4096; k++) {
        Function f;
        try {
          long v = currentProgram.getMemory().getInt(t.add(4L * k)) & 0xFFFFFFFFL;
          f = fm.getFunctionAt(t.getAddressSpace().getAddress(v));
        } catch (Exception e) {
          break;
        }
        if (f == null) break;
        out.add(f);
      }
    }
    if (!out.isEmpty()) viaTable.add(in);
    return out;
  }

  public void run() throws Exception {
    String[] a = getScriptArgs();
    if (a.length != 3) throw new IllegalArgumentException("usage: FrameLoops <tick hex> <out.tsv> <fn,...>");
    tick = Long.parseLong(a[0], 16);
    listing = currentProgram.getListing();
    fm = currentProgram.getFunctionManager();
    Map<String, Function> byName = new HashMap<>();
    for (Function f : fm.getFunctions(true)) byName.putIfAbsent(f.getName(), f);
    List<Function> targets = new ArrayList<>();
    for (String n : a[2].split(",")) {
      Function f = byName.get(n);
      if (f == null) throw new IllegalArgumentException("no function " + n);
      targets.add(f);
    }

    // call graph and tick readers
    Map<Function, Set<Function>> calls = new HashMap<>();
    Map<Function, Integer> readKind = new HashMap<>();
    ghidra.program.model.lang.Register ahr = currentProgram.getRegister("AH");
    ahReg = new Varnode(ahr.getAddress(), ahr.getMinimumByteSize());
    for (Function f : fm.getFunctions(true)) {
      Set<Function> cs = new LinkedHashSet<>();
      Set<Function> direct = new HashSet<>(), table = new HashSet<>();
      for (Instruction in : listing.getInstructions(f.getBody(), true)) {
        List<Function> c = callees(in);
        (viaTable.contains(in) ? table : direct).addAll(c);
        cs.addAll(c);
      }
      for (Function g : table) if (!direct.contains(g)) tableEdges.add(Arrays.asList(f, g));
      int k = scanTick(listing.getInstructions(f.getBody(), true));
      if (k != 0) readKind.put(f, k);
      calls.put(f, cs);
    }
    // per function: its loops with the calls inside them
    BasicBlockModel bbm = new BasicBlockModel(currentProgram);
    List<Object[]> allLoops = new ArrayList<>();   // {fn, lo, hi, nblocks, List<Object[]{callee, site}>, readsTick, unresolved}
    for (Function f : fm.getFunctions(true)) {
      List<CodeBlock> blocks = new ArrayList<>();
      Map<Address, Integer> idx = new HashMap<>();
      CodeBlockIterator it = bbm.getCodeBlocksContaining(f.getBody(), monitor);
      while (it.hasNext()) { CodeBlock b = it.next(); idx.put(b.getFirstStartAddress(), blocks.size()); blocks.add(b); }
      int n = blocks.size();
      List<List<Integer>> succ = new ArrayList<>();
      boolean[] selfLoop = new boolean[n];
      for (int i = 0; i < n; i++) {
        List<Integer> s = new ArrayList<>();
        CodeBlockReferenceIterator ri = blocks.get(i).getDestinations(monitor);
        while (ri.hasNext()) {
          CodeBlockReference r = ri.next();
          if (r.getFlowType().isCall()) continue;
          Integer j = idx.get(r.getDestinationAddress());
          if (j != null) { s.add(j); if (j == i) selfLoop[i] = true; }
        }
        succ.add(s);
      }
      // Tarjan's strongly connected components, iterative
      int[] index = new int[n], low = new int[n], comp = new int[n];
      Arrays.fill(index, -1);
      boolean[] on = new boolean[n];
      Deque<Integer> stack = new ArrayDeque<>();
      int counter = 0, ncomp = 0;
      for (int s0 = 0; s0 < n; s0++) {
        if (index[s0] >= 0) continue;
        Deque<int[]> work = new ArrayDeque<>();
        work.push(new int[]{s0, 0});
        index[s0] = low[s0] = counter++;
        stack.push(s0); on[s0] = true;
        while (!work.isEmpty()) {
          int[] fr = work.peek();
          int v = fr[0];
          if (fr[1] < succ.get(v).size()) {
            int w = succ.get(v).get(fr[1]++);
            if (index[w] < 0) {
              index[w] = low[w] = counter++;
              stack.push(w); on[w] = true;
              work.push(new int[]{w, 0});
            } else if (on[w]) low[v] = Math.min(low[v], index[w]);
          } else {
            work.pop();
            if (!work.isEmpty()) low[work.peek()[0]] = Math.min(low[work.peek()[0]], low[v]);
            if (low[v] == index[v]) {
              int w;
              do { w = stack.pop(); on[w] = false; comp[w] = ncomp; } while (w != v);
              ncomp++;
            }
          }
        }
      }
      Map<Integer, List<Integer>> members = new HashMap<>();
      for (int i = 0; i < n; i++) members.computeIfAbsent(comp[i], k -> new ArrayList<>()).add(i);
      for (List<Integer> m : members.values()) {
        if (m.size() == 1 && !selfLoop[m.get(0)]) continue;
        long lo = Long.MAX_VALUE, hi = 0;
        List<Object[]> cs = new ArrayList<>();
        boolean rt = false;
        int unresolved = 0;
        for (int i : m) {
          CodeBlock b = blocks.get(i);
          lo = Math.min(lo, b.getMinAddress().getOffset());
          hi = Math.max(hi, b.getMaxAddress().getOffset());
          if (scanTick(listing.getInstructions(b, true)) != 0) rt = true;
          for (Instruction in : listing.getInstructions(b, true)) {
            List<Function> c = callees(in);
            if (in.getFlowType().isCall() && c.isEmpty()) unresolved++;
            for (Function g : c) cs.add(new Object[]{g, in.getAddress()});
          }
        }
        allLoops.add(new Object[]{f, lo, hi, m.size(), cs, rt, unresolved});
      }
    }
    // waiters: functions with a loop that reads the tick (a spin wait); reading it once (an
    // animation phase) is not waiting
    Set<Function> readers = readKind.keySet();
    Set<Function> waiters = new HashSet<>();
    for (Object[] l : allLoops) if ((Boolean) l[5]) waiters.add((Function) l[0]);
    Set<Function> tickReach = new HashSet<>(waiters);
    for (boolean changed = true; changed; ) {
      changed = false;
      for (Map.Entry<Function, Set<Function>> e : calls.entrySet())
        if (!tickReach.contains(e.getKey()))
          for (Function c : e.getValue())
            if (tickReach.contains(c)) { tickReach.add(e.getKey()); changed = true; break; }
    }
    List<Object[]> loops = new ArrayList<>();
    for (Object[] l : allLoops) {
      boolean frame = (Boolean) l[5];
      @SuppressWarnings("unchecked") List<Object[]> cs = (List<Object[]>) l[4];
      for (Object[] c : cs) if (tickReach.contains((Function) c[0])) frame = true;
      if (frame) loops.add(l);
    }

    StringBuilder sb = new StringBuilder();
    List<String> rn = new ArrayList<>();
    for (Function f : readers) {
      int k = readKind.get(f);
      rn.add(f.getName() + TAB + ((k & TICK) != 0 ? "tick" : "") + (k == (TICK | DOSTIME) ? "+" : "")
             + ((k & DOSTIME) != 0 ? "dostime" : "") + TAB + (waiters.contains(f) ? "wait" : "read"));
    }
    Collections.sort(rn);
    for (String n : rn) sb.append("R").append(TAB).append(n).append(NL);

    // functions that own a frame loop: a chain through one of them reaches the target only
    // from inside that other loop
    Set<Function> frameFns = new HashSet<>();
    for (Object[] l : loops) frameFns.add((Function) l[0]);
    for (Function t : targets) {
      // shortest call chain from every function to t (reverse BFS); "direct" avoids frameFns
      Map<Function, Function> nextToT = shortest(calls, Collections.singleton(t), Collections.emptySet());
      Set<Function> avoid = new HashSet<>(frameFns);
      avoid.remove(t);
      Map<Function, Function> nextDirect = shortest(calls, Collections.singleton(t), avoid);
      Map<Function, Function> nextToTick = shortest(calls, waiters, Collections.emptySet());
      List<String> rows = new ArrayList<>();
      for (Object[] l : loops) {
        @SuppressWarnings("unchecked") List<Object[]> cs = (List<Object[]>) l[4];
        String viaT = null, viaDirect = null, viaTick = (Boolean) l[5] ? "self" : null;
        for (Object[] c : cs) {
          Function g = (Function) c[0];
          if (viaDirect == null && (g == t || !avoid.contains(g) && nextDirect.containsKey(g)))
            viaDirect = chain(g, (Address) c[1], nextDirect, t);
          if (viaT == null && (g == t || nextToT.containsKey(g)))
            viaT = chain(g, (Address) c[1], nextToT, t);
          if (viaTick == null && (waiters.contains(g) || nextToTick.containsKey(g)))
            viaTick = chain(g, (Address) c[1], nextToTick, null);
        }
        if (viaT == null) continue;
        rows.add((viaDirect != null ? "0" : "1") + String.join(TAB, "L", t.getName(),
            ((Function) l[0]).getName(), Long.toHexString((Long) l[1]), Long.toHexString((Long) l[2]),
            l[3].toString(), l[6].toString(), viaDirect != null ? "direct" : "nested",
            viaDirect != null ? viaDirect : viaT, viaTick) + NL);
      }
      Collections.sort(rows);          // direct ones first
      for (String r : rows) sb.append(r.substring(1));
      if (rows.isEmpty()) {
        int callers = 0;
        for (Set<Function> cs : calls.values()) if (cs.contains(t)) callers++;
        sb.append("N").append(TAB).append(t.getName()).append(TAB).append(callers).append(NL);
      }
    }
    Files.write(Paths.get(a[1]), sb.toString().getBytes(StandardCharsets.UTF_8));
    println("FrameLoops readers=" + readers.size() + " waiters=" + waiters.size() + " frame_loops=" + loops.size() + " targets=" + targets.size());
  }

  // f -> the next function on a shortest call chain from f to a member of goal (goal members
  // themselves are not keys)
  static Map<Function, Function> shortest(Map<Function, Set<Function>> calls, Set<Function> goal,
                                           Set<Function> avoid) {
    Map<Function, Set<Function>> rev = new HashMap<>();
    for (Map.Entry<Function, Set<Function>> e : calls.entrySet())
      for (Function c : e.getValue()) rev.computeIfAbsent(c, k -> new LinkedHashSet<>()).add(e.getKey());
    Map<Function, Function> next = new HashMap<>();
    Deque<Function> q = new ArrayDeque<>(goal);
    Set<Function> seen = new HashSet<>(goal);
    while (!q.isEmpty()) {
      Function x = q.poll();
      for (Function p : rev.getOrDefault(x, Collections.emptySet()))
        if (!avoid.contains(p) && seen.add(p)) { next.put(p, x); q.add(p); }
    }
    return next;
  }

  // a call edge (caller, callee) that exists only as a call-table candidate
  Set<List<Function>> tableEdges = new HashSet<>();

  // "callee@site>next>..."; a hop through a call table is marked "~>" (and the loop's own call
  // site "@site~" when it is a table call)
  String chain(Function g, Address site, Map<Function, Function> next, Function goal) {
    Instruction at = listing.getInstructionAt(site);
    StringBuilder s = new StringBuilder(g.getName()).append('@').append(site.toString())
        .append(viaTable.contains(at) ? "~" : "");
    Set<Function> seen = new HashSet<>();
    Function x = g;
    while (next.containsKey(x) && x != goal && seen.add(x)) {
      Function y = next.get(x);
      s.append(tableEdges.contains(Arrays.asList(x, y)) ? "~>" : ">").append(y.getName());
      x = y;
    }
    return s.toString();
  }
}

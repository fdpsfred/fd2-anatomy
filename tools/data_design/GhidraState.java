// Prints the state of the current program for tools/data_design/: whether it has unsaved changes,
// its modification number, the last-modified time of its saved file, and the identity of the open
// program object (the Ghidra process's start time and the object's identity: a reopened program,
// or a restarted Ghidra, is another identity). With the argument "digest" it also prints a SHA-256
// over what the text snapshot (tools/ghidra_snapshot/) leaves out but an apply may change: every
// reference (from, to, type, operand, source, primary) and every equate (name, value, the operands
// it is set on). Changes nothing.
//@category FD2
import ghidra.app.script.GhidraScript;
import ghidra.program.model.address.Address;
import ghidra.program.model.symbol.Equate;
import ghidra.program.model.symbol.EquateReference;
import ghidra.program.model.symbol.Reference;
import ghidra.program.model.symbol.ReferenceManager;
import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;

public class GhidraState extends GhidraScript {
    @Override
    public void run() throws Exception {
        println("Program: " + currentProgram.getName());
        long start = ManagementFactory.getRuntimeMXBean().getStartTime();
        println("state changed=" + currentProgram.isChanged()
                + " mod=" + currentProgram.getModificationNumber()
                + " saved=" + currentProgram.getDomainFile().getLastModifiedTime()
                + " ident=" + start + "-" + System.identityHashCode(currentProgram));
        String[] args = getScriptArgs();
        if (args.length > 0 && args[0].equals("digest")) {
            List<String> lines = new ArrayList<>();
            ReferenceManager rm = currentProgram.getReferenceManager();
            Iterator<Address> it = rm.getReferenceSourceIterator(currentProgram.getMinAddress(), true);
            int nrefs = 0;
            while (it.hasNext()) {
                Address from = it.next();
                for (Reference r : rm.getReferencesFrom(from)) {
                    lines.add("R " + from + " " + r.getToAddress() + " " + r.getReferenceType() + " "
                            + r.getOperandIndex() + " " + r.getSource() + " " + r.isPrimary());
                    nrefs++;
                }
            }
            int neq = 0;
            Iterator<Equate> eqs = currentProgram.getEquateTable().getEquates();
            while (eqs.hasNext()) {
                Equate e = eqs.next();
                neq++;
                for (EquateReference er : e.getReferences()) {
                    lines.add("E " + e.getName() + " " + e.getValue() + " " + er.getAddress() + " "
                            + er.getOpIndex() + " " + er.getDynamicHashValue());
                }
                lines.add("E " + e.getName() + " " + e.getValue());
            }
            Collections.sort(lines);
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            for (String l : lines) {
                md.update(l.getBytes(StandardCharsets.UTF_8));
                md.update((byte) '\n');
            }
            StringBuilder hex = new StringBuilder();
            for (byte b : md.digest()) {
                hex.append(String.format("%02x", b));
            }
            println("digest " + hex + " refs=" + nrefs + " equates=" + neq);
        }
    }
}

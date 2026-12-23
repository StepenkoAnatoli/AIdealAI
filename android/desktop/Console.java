package io.github.stepenkoanatoli.aidal;

import java.io.*;
import java.nio.charset.StandardCharsets;

/** Optional local terminal for the same engine and simulation as the phone. */
public final class Console {
    public static void main(String[] args) throws IOException {
        if (args.length!=1 || !args[0].matches("0[.]6B|1\\.7B|4B|8B")) {
            throw new IllegalArgumentException("Choose 0.6B, 1.7B, 4B or 8B");
        }
        Weights model=null;
        for (Weights w:Weights.ALL) if (w.label.equals("Qwen3 "+args[0])) model=w;
        if(model==null) throw new IllegalArgumentException("Unknown model");
        File dir=new File("build/weights");
        if (!dir.isDirectory() && !dir.mkdirs()) throw new IOException("Cannot create "+dir);
        System.out.println("Aidal 0.008 (runs Qwen3) · "+model.label+" · "+model.space());
        File file=model.install(dir,()->false,s->System.err.print("\r"+s+"    "));
        System.err.println();
        try (LocalAI ai=new LocalAI(file,4)) {
            if(model==Weights.ALL[0])ai.chatStrength=ChatWeights.SCALE;
            Civilization world=new Civilization(42);
            System.out.println(ai.parameters+" parameters · /year GOAL · /ideals TEXT · /clear · /quit");
            BufferedReader reader=new BufferedReader(new InputStreamReader(System.in,StandardCharsets.UTF_8));
            for (;;) {
                System.out.print("> ");System.out.flush();
                String line=reader.readLine();
                if(line==null || line.equals("/quit")) return;
                try {
                    if(line.equals("/clear")) {
                        ai.clear();world=new Civilization(42);
                    } else if(line.startsWith("/ideals ")) {
                        String values=line.substring(8).trim();
                        if(values.isEmpty() || values.length()>750) throw new IllegalArgumentException("Use 1 to 750 characters.");
                        ai.clear();ai.ideals=values;
                    } else if(line.equals("/ideals")) {
                        System.out.println(ai.ideals);
                    } else if(line.startsWith("/year ")) {
                        String ballot=world.ballot(line.substring(6));
                        System.out.println(ballot);
                        int vote=ai.choose(ballot,()->false);
                        ai.world="AI chose "+Civilization.POLICY[vote]+"\n"+world.enact(vote);
                        System.out.println(ai.world);
                    } else {
                        if(line.trim().isEmpty() || line.length()>1800) throw new IllegalArgumentException("Use 1 to 1800 characters.");
                        String reply=ai.answer(line,x->{},()->false,(int)System.nanoTime());
                        System.out.println(reply+(ai.clipped?" [length limit]":""));
                    }
                } catch(IllegalArgumentException e) { System.out.println(e.getMessage()); }
            }
        }
    }
}

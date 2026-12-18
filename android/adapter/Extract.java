package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.nio.file.*;

public final class Extract {
    public static void main(String[] args) throws Exception {
        File base = new File(args[0]);
        if (!Weights.ALL[0].valid(base,()->false,s->{})) throw new IOException("Wrong base file");
        try (LocalAI ai=new LocalAI(base,4);
             DataOutputStream out=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(args[2])))) {
            int i=0;
            for(String line:Files.readAllLines(Paths.get(args[1]))) {
                if(Boolean.getBoolean("cold")) ai.clear();
                float[] row=ai.goalInput(line.split("\t",2)[1],()->false);
                for(float value:row) out.writeFloat(value);
                if (++i%20==0) System.err.println("Extracted "+i);
            }
        }
    }
}

package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.nio.file.*;

public class Score {
    public static void main(String[] args) throws Exception {
        int correct=0, baseline=0, total=0;
        try(DataInputStream in=new DataInputStream(new BufferedInputStream(new FileInputStream(args.length==0?"build/test.bin":args[0])))) {
            System.out.println("id,expected,frozen,adapted,close");
            for(String line:Files.readAllLines(Paths.get(args.length<2?"adapter/test.tsv":args[1]))) {
                int expected=Integer.parseInt(line.split("\t")[0]);
                float[] row=new float[1032];
                for(int i=0;i<row.length;i++) row[i]=in.readFloat();
                double[] raw=new double[8];
                for(int i=0;i<8;i++) raw[i]=row[i];
                double[] scores=GoalAdapter.scores(row,line.split("\t",2)[1]);
                int before=GoalAdapter.best(raw), after=GoalAdapter.best(scores);
                if(before==expected) baseline++;
                if(after==expected) correct++;
                System.out.println(++total+","+expected+","+before+","+after+","+GoalAdapter.closeCall(scores));
            }
            if(in.read()!=-1) throw new IOException("Extra samples");
        }
        System.err.println("Frozen "+baseline+" adapted "+correct+" of "+total);
    }
}

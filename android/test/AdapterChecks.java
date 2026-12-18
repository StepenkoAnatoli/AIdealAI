package io.github.stepenkoanatoli.aidealai;

import java.nio.file.*;
import java.util.*;
import java.security.MessageDigest;

public class AdapterChecks {
    static void require(boolean pass) { if(!pass)throw new AssertionError(); }
    public static void main(String[] args)throws Exception{
        byte[] data=Base64.getDecoder().decode(GoalWeights.DATA);
        StringBuilder digest=new StringBuilder();
        for(byte b:MessageDigest.getInstance("SHA-256").digest(data))digest.append(String.format("%02x",b));
        require(digest.toString().equals("341f2841d5f516229a1a23a8d00a8398455c4e0d801d5a90d934fd787972d4bc"));
        require(data.length==6198*4);
        float[] row=new float[1032];
        double[] bias=GoalAdapter.scores(row);
        for(int i=0;i<8;i++){
            row[i]=10000;
            double[] logits=GoalAdapter.scores(row);
            require(GoalAdapter.best(logits)==i&&!GoalAdapter.closeCall(logits));
            require(Math.abs(logits[i]-10000-bias[i])<1e-7);
            row[i]=0;
        }
        require(GoalAdapter.closeCall(new double[8]));
        Set<String> prompts=new HashSet<>();
        for(String split:new String[]{"train","dev","test"}){
            int[] freq=new int[8];
            for(String line:Files.readAllLines(Paths.get("adapter/"+split+".tsv"))){
                String[] fields=line.split("\t");
                require(fields.length==2&&prompts.add(fields[1].trim().toLowerCase(Locale.ROOT)));
                freq[Integer.parseInt(fields[0])]++;
            }
            for(int f:freq) require(f==(split.equals("train")?50:10));
        }
        List<String> test=Files.readAllLines(Paths.get("adapter/test.tsv"));
        List<String> results=Files.readAllLines(Paths.get("adapter/predictions.csv"));
        int frozen=0,trained=0;
        require(results.size()==test.size()+1);
        for(int i=1;i<results.size();i++){
            String[] fields=results.get(i).split(",");
            require(Integer.parseInt(fields[0])==i&&test.get(i-1).startsWith(fields[1]+"\t"));
            if(fields[1].equals(fields[2])) frozen++;
            if(fields[1].equals(fields[3])) trained++;
        }
        require(frozen==19 && trained==62);
        System.out.println("Adapter digest, residual, splits and recorded scores verified. Frozen "+frozen+", adapted "+trained+" of 80.");
    }
}

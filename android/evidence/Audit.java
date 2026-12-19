package io.github.stepenkoanatoli.aidealai;
import java.util.*;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;

/** Apply the phone's exact tools to externally sourced test questions. No scoring model. */
public class Audit {
    static String decode(String s){
        return new String(Base64.getDecoder().decode(s),StandardCharsets.UTF_8);
    }
    public static void main(String[] args)throws Exception{
        int routed=0,total=0,found=0,available=0,declined=0,impossible=0;
        for(String row:Files.readAllLines(Path.of("build/audit.tsv"))){
            String[] x=row.split("\t");
            String q=decode(x[1]);
            if(!x[0].equals("memory")){
                total++;
                if(Reasoning.answer(q)!=null||Memory.query(q)!=null||Evidence.recognizes(q))routed++;
                continue;
            }
            List<String[]> turns=new ArrayList<>();
            Set<String> marked=new HashSet<>();
            for(int j=2;j<x.length;j++){
                String s=decode(x[j].substring(1));
                if(x[j].startsWith("+"))marked.add(s);
                turns.add(new String[]{s,""});
            }
            // Put every test turn outside the six latest turns to isolate old-message retrieval.
            for(int j=0;j<6;j++)turns.add(new String[]{"",""});
            Memory.Match result=new Memory().recall(q,turns);
            if(!marked.isEmpty()){
                available++;
                for(String key:marked)if(result.notes.equals("Earlier user message = "+key+"\n")){found++;break;}
            }else{
                impossible++;if(result.notes.isEmpty())declined++;
            }
        }
        System.out.printf("Exact tool triggers %d/%d. Old-message evidence %d/%d. No notes when no user turns marked %d/%d.%n",routed,total,found,available,declined,impossible);
    }
}

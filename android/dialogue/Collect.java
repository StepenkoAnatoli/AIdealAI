package io.github.stepenkoanatoli.aidealai;
import java.io.*;
import java.nio.file.*;
import java.util.*;

public class Collect {
    static List<String[]> examples(String split)throws IOException{
        List<String[]> rows=new ArrayList<>();
        for(String line:Files.readAllLines(Paths.get((split.equals("external")||split.equals("train6")||(split.equals("train8")||split.equals("train7"))||split.equals("dev7")?"build/":"dialogue/")+split+".tsv"))){
            String[] fields=line.split("\t",-1);
            if(fields.length<2||fields.length%2!=0||Arrays.asList(fields).contains(""))throw new IllegalArgumentException(line);
            rows.add(fields);
        }
        return rows;
    }
    static void restore(LocalAI ai,String[] fields){
        List<String[]> prior=new ArrayList<>();
        for(int i=0;i<fields.length-2;i+=2)prior.add(new String[]{fields[i],fields[i+1]});
        ai.restore(prior);
    }
    public static void main(String[] args)throws Exception{
        File base=new File(args[0]);
        if(!Weights.ALL[0].valid(base,()->false,x->{}))throw new IOException("Wrong base");
        try(LocalAI ai=new LocalAI(base,Integer.getInteger("threads",4))){
            TreeSet<Integer> vocab=new TreeSet<>();for(int id:ChatWeights.IDS)vocab.add(id);
            for(String[] row:examples(System.getProperty("corpus","train7")))
                for(int id:ai.tokenizeReply(row[row.length-1]))vocab.add(id);
            int[] ids=vocab.stream().mapToInt(Integer::intValue).toArray();
            System.err.println("Vocabulary "+ids.length);for(int a=1;a<args.length;a++){
                String split=args[a];
                try(DataOutputStream out=new DataOutputStream(new BufferedOutputStream(new FileOutputStream("build/chat-"+split+System.getProperty("part","")+".bin")))){
                    out.writeInt(ids.length);
                    for(int id:ids)out.writeInt(id);
                    int count=0;
                    List<String[]> set=examples(split);for(String[] fields:set.subList(Integer.getInteger("start",0),Integer.getInteger("end",set.size()))){
                        restore(ai,fields);
                        int[] target=ai.tokenizeReply(fields[fields.length-1]);
                        float[] features=ai.trainingRow(fields[fields.length-2],target,ids);
                        out.writeInt(target.length);
                        for(float x:features)out.writeFloat(x);
                        if(++count%10==0)System.err.println(split+" replies "+count);
                    }
                }
            }
        }
    }
}

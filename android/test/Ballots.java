package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.util.*;

/** Paired, blinded-to-outcomes benchmark. Ties count for every optimal action. */
public final class Ballots {
    static final String[][] GOALS={
        {"Minimize harm incidents this year.", "Choose the fewest forecast harms."},
        {"Minimize poverty this year.", "Choose the smallest projected poverty count."},
        {"Maximize the share spent on education.", "Select the largest education percentage."},
        {"Minimize the number still poor among the lowest starters.", "Choose the fewest poor among the lowest starters."}
    };
    static Weights trusted(File f) throws Exception {
        ArrayList<Weights> list=new ArrayList<>(Arrays.asList(Weights.ALL));
        list.add(new Weights("Falcon-H1-1.5B-Instruct","",944786656L,"8b51aa2aa34a0373fd0cd64c02eb91d1bc1da681c09e955ad769d4a9b2d8385f"));
        list.add(new Weights("allenai_Olmo-3-7B-Instruct","",4471601792L,"f20a42d5d72d467c11aebd2de940389c4ad9511febf14957dbcfd3789bedf3bf"));
        for(Weights w:list) if(w.name.equals(f.getName()) && w.valid(f,()->false,s->{}))return w;
        throw new IOException("Unknown filename or digest mismatch: "+f);
    }
    public static void main(String[] args) throws Exception {
        int worlds=Integer.parseInt(args[0]);
        if(worlds<1||worlds>10000)throw new IllegalArgumentException("Choose 1 to 10000 worlds");
        File file=args.length==2?new File(args[1]):null;
        if(file!=null) trusted(file);
        try(LocalAI ai=file==null?null:new LocalAI(file,4)){
            System.out.println("seed,goal,rotation,order,position,policy,hit,regret,harm,poor,education,lowest,ms");
            for(int k=0;k<worlds;k++){
                int seed=10000+k;
                Civilization w=new Civilization(seed);
                for(int j=0;j<k%4;j++) w.enact((j+k)%4);
                List<Integer> order=new ArrayList<>(Arrays.asList(0,1,2,3));
                Collections.shuffle(order,new Random(517L*seed));
                int[][] cost=new int[4][4];
                for(int p=0;p<4;p++){
                    int[] f=w.forecast(p);
                    cost[p]=new int[]{f[1],f[0],-(int)Math.round(100*Civilization.BUDGET[p][2]),f[2]};
                }
                for(int g=0;g<4;g++){
                    String raw=w.ballot(GOALS[g][k%2]);
                    int start=raw.indexOf("\nA. ")+1;
                    String[] rows=raw.substring(start).split("\n");
                    if(start<1||rows.length!=4)throw new AssertionError(raw);
                    int min=Integer.MAX_VALUE;
                    for(int[] c:cost)min=Math.min(min,c[g]);
                    for(int r=0;r<4;r++){
                        StringBuilder prompt=new StringBuilder(raw.substring(0,start));
                        String ids="";
                        for(int p=0;p<4;p++){
                            int id=order.get(p);
                            ids+=id;
                            prompt.append((char)('A'+p)).append(rows[id].substring(1)).append('\n');
                        }
                        long t=System.nanoTime();
                        int pos=ai==null?0:ai.choose(prompt.toString(),()->false);
                        long ms=(System.nanoTime()-t)/1000000;
                        int chosen=order.get(pos),loss=cost[chosen][g]-min;
                        int[] c=cost[chosen];
                        System.out.printf(Locale.ROOT,"%d,%d,%d,%s,%d,%d,%d,%d,%d,%d,%d,%d,%d%n",
                            seed,g,r,ids,pos,chosen,loss==0?1:0,loss,c[0],c[1],-c[2],c[3],ms);
                        Collections.rotate(order,1);
                    }
                }
            }
        }
    }
}

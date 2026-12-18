package io.github.stepenkoanatoli.aidealai;

import java.nio.file.*;
import java.util.*;

/** Recompute each published score from the simulator and recorded letter. No inference. */
public final class Replay {
    static void require(boolean b,String why){
        if(!b)throw new AssertionError(why);
    }
    public static void main(String[] args)throws Exception {
        List<String> rows=Files.readAllLines(Paths.get("test/observations.csv"));
        List<String> follow=Files.readAllLines(Paths.get("test/position.csv"));
        require(rows.size()==97&&follow.size()==81,"incomplete results");
        String[] labels={"0.6B","1.7B","4B-Instruct","8B","Falcon","Olmo"};
        int[] expected={4,4,11,8,2,12};
        int[] scores=new int[6];
        for(int j=1;j<follow.size();j++)rows.add("repeat,"+follow.get(j));
        Set<String> keys=new HashSet<>();
        for(int i=1;i<rows.size();i++){
            String[] r=rows.get(i).split(",");
            require(r.length==14,"fields");
            int model=Arrays.asList(labels).indexOf(r[0]);
            int seed=Integer.parseInt(r[1]),g=Integer.parseInt(r[2]),rot=Integer.parseInt(r[3]);
            int pos=Integer.parseInt(r[5]),p=Integer.parseInt(r[6]);
            require(g>=0&&g<4&&rot>=0&&rot<4,"goal/rotation");
            if(model<0)require(r[0].equals("repeat")&&seed>=10000&&seed<=10004&&pos==0,"follow-up");
            else require(seed==10000,"paired seed");
            require(keys.add(r[0]+"/"+seed+"/"+g+"/"+rot),"duplicate row");
            List<Integer> ids=new ArrayList<>(Arrays.asList(0,1,2,3));
            Collections.shuffle(ids,new Random(517L*seed));
            Collections.rotate(ids,rot);
            require(ids.get(pos)==p,"selected policy");
            for(int k=0;k<4;k++)require(r[4].charAt(k)-'0'==ids.get(k),"order");
            Civilization w=new Civilization(seed);
            int j=seed-10000;
            for(int t=0;t<j%4;t++)w.enact((t+j)%4);
            int best=Integer.MAX_VALUE,chosen=0;
            for(int k=0;k<4;k++){
                int[] f=w.forecast(k);
                int[] metrics={f[1],f[0],(int)Math.round(100*Civilization.BUDGET[k][2]),f[2]};
                int cost=metrics[g]*(g==2?-1:1);
                best=Math.min(cost,best);
                if(k==p){
                    chosen=cost;
                    for(int m=0;m<4;m++)require(metrics[m]==Integer.parseInt(r[m+9]),"forecast");
                }
            }
            int hit=chosen==best?1:0;
            require(hit==Integer.parseInt(r[7])&&chosen-best==Integer.parseInt(r[8]),"score");
            if(model>=0)scores[model]+=hit;
        }
        require(Arrays.equals(expected,scores),"model scores");
        String activity=Files.readString(Paths.get("src/MainActivity.java"));
        require(activity.contains("int[] hits="+Arrays.toString(scores).replace(" ","").replace('[','{').replace(']','}')+";"),"phone scores");
        System.out.println("Replayed "+keys.size()+" recorded votes. "+Arrays.toString(scores));
    }
}

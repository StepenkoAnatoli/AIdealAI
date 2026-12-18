package io.github.stepenkoanatoli.aidealai;

import java.util.*;

/** Independently vary the controls, alternate governments, and stress rare demographics. */
public class LongRun {
    public static void main(String[] args){
        long years=0;
        int min=Integer.MAX_VALUE,max=0;
        for(int i=0;i<48;i++){
            int trade=i%2==0?0:100, care=(i/2)%2==0?0:100;
            Civilization w=new Civilization(879221+i,7,trade,care);
            Random random=new Random(i);
            for(int y=0;y<125;y++){
                Civilization.State previous=w.current();
                int choice=random.nextInt(4);
                w.enact(choice);
                for(int p=0;p<4;p++){
                    Civilization.State alt=w.outcome(p);
                    Lifetimes.check(previous,alt,p);
                    for(Economy.Region r:alt.regions){
                        if(trade==0)Lifetimes.equal(r.trade,0);
                        if(care==0)Lifetimes.require(r.treated==0);
                        if(care==100)Lifetimes.equal(r.prevention,0);
                    }
                }
                min=Math.min(min,w.current().people());
                max=Math.max(max,w.current().people());
                years++;
            }
        }
        System.out.println(years+" alternate-policy years, population range "+min+" to "+max);
    }
}

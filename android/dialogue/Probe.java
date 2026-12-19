package io.github.stepenkoanatoli.aidealai;
import java.io.*;
public class Probe {
    public static void main(String[] args)throws Exception{
        File base=new File(args[0]);
        if(!Weights.ALL[0].valid(base,()->false,x->{}))throw new IOException("Wrong base");
        try(LocalAI ai=new LocalAI(base,4)){
            System.out.println("set\tcase\tmode\tanswer");
            int seed=707;
            for(String split:new String[]{"hebrew","reason","talk"}){
                var set=Collect.examples(split);
                for(int i:new int[]{0,3,5,8}){
                    var fields=set.get(i);seed++;
                    for(int mode=0;mode<2;mode++){
                        Collect.restore(ai,fields);
                        ai.chatStrength=mode*ChatWeights.SCALE;
                        String reply=ai.answer(fields[fields.length-2],x->{},()->false,seed);
                        System.out.println(split+"\t"+(i+1)+"\t"+mode+"\t"+reply.replaceAll("\\s+"," "));
                    }
                }
            }
        }
    }
}

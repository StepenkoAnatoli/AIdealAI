package io.github.stepenkoanatoli.aidealai;
import java.io.*;
public class Sample {
    public static void main(String[] args)throws Exception{
        File base=new File(args[0]);
        if(!Weights.ALL[0].valid(base,()->false,x->{}))throw new IOException("Wrong base");
        try(LocalAI ai=new LocalAI(base,4)){
            int i=0;
            System.out.println("case\tmode\ttokens\tclipped\tanswer");
            for(String[] fields:Collect.examples("test")){
                i++;
                for(int on=0;on<2;on++){
                    Collect.restore(ai,fields);
                    ai.chatStrength=on*ChatWeights.SCALE;
                    String reply=ai.answer(fields[fields.length-2],x->{},()->false,500+i);
                    System.out.println(i+"\t"+on+"\t"+ai.tokens+"\t"+ai.clipped+"\t"+reply.replaceAll("\\s+"," "));
                }
            }
        }
    }
}

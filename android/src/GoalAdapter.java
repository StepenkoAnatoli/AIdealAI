package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

/** Only for the verified Qwen3 0.6B Q4_K_M base on the World goal prompt. */
final class GoalAdapter {
    static final String[] LABELS={"Poverty","Safety","Opportunity","Hunger","Jobs","Health","Education","Balance"};
    private static final int RANK=8, WIDTH=1024, OFFSET=(WIDTH+1)*RANK;
    private static final float[] W=new float[OFFSET+8*RANK];
    private static final Map<String,byte[]> TERMS=new HashMap<>();
    private static final float SCALE;
    static {
        byte[] raw=Base64.getDecoder().decode(String.join("",GoalWeights.DATA));
        try(DataInputStream in=new DataInputStream(new GZIPInputStream(new ByteArrayInputStream(raw)))){
            for(int i=0;i<W.length;i++) W[i]=in.readFloat();
            int count=in.readInt();
            SCALE=in.readFloat();
            for(int i=0;i<count;i++){
                String term=in.readUTF();
                byte[] weights=new byte[8];
                in.readFully(weights);
                TERMS.put(term,weights);
            }
            if(in.read()!=-1||TERMS.size()!=count) throw new IOException("Adapter length");
        }catch(IOException e){throw new ExceptionInInitializerError(e);}
    }
    static double[] scores(float[] row,String request){
        double[] logits=scores(row);
        Set<String> keys=new HashSet<>();
        for(String word:request.toLowerCase(Locale.ROOT).split("[^a-z]+")){
            if(word.isEmpty()||!keys.add(word))continue;
            String w="^"+word+"$";
            for(int n=3;n<=5;n++)for(int i=0;i+n<=w.length();i++)keys.add("#"+w.substring(i,i+n));
        }
        int norm=0;
        int[] sum=new int[8];
        for(String key:keys){
            byte[] weight=TERMS.get(key);
            if(weight==null)continue;
            int value=key.startsWith("#")?1:3;
            norm+=value*value;
            for(int k=0;k<8;k++) sum[k]+=value*weight[k];
        }
        if(norm>0)for(int k=0;k<8;k++) logits[k]+=8.0*SCALE*sum[k]/Math.sqrt(norm);
        return logits;
    }
    static double[] scores(float[] row) {
        if(row.length!=WIDTH+8) throw new IllegalArgumentException("Base shape");
        double[] logits=new double[8];
        for(int k=0;k<8;k++) logits[k]=row[k];
        for(int j=0;j<RANK;j++) {
            double z=W[WIDTH*RANK+j];
            for(int i=0;i<WIDTH;i++) z+=(double)row[i+8]*W[i*RANK+j];
            for(int k=0;k<8;k++) logits[k]+=z*W[OFFSET+j*8+k];
        }
        return logits;
    }
    static int best(double[] logits) {
        int best=0;
        for(int k=1;k<8;k++) if(logits[k]>logits[best]) best=k;
        return best;
    }
    static boolean closeCall(double[] logits) {
        double[] sorted=logits.clone();
        Arrays.sort(sorted);
        return sorted[7]-sorted[6]<1;
    }
}

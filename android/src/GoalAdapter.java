package io.github.stepenkoanatoli.aidealai;

import java.nio.ByteBuffer;
import java.util.Arrays;
import java.util.Base64;

/** Only for the verified Qwen3 0.6B Q4_K_M base on the World goal prompt. */
final class GoalAdapter {
    static final String[] LABELS={"Poverty","Safety","Opportunity","Hunger","Jobs","Health","Education","Balance"};
    private static final int RANK=6, WIDTH=1024, OFFSET=(WIDTH+1)*RANK;
    private static final float[] W=new float[OFFSET+8*RANK];
    static {
        ByteBuffer bytes=ByteBuffer.wrap(Base64.getDecoder().decode(GoalWeights.DATA));
        if(bytes.remaining()!=W.length*4) throw new IllegalStateException("Adapter length");
        bytes.asFloatBuffer().get(W);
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

package io.github.stepenkoanatoli.aidealai;
import java.util.*;

/** Goal-conditioned linear ranker trained on forecasts, never realized outcomes. */
public final class Learn {
    static final double[][] weights=new double[4][4];
    static int predict(int[][] x,int g,boolean train){
        double[] s=new double[4];
        double[][] z=new double[4][4];
        for(int j=0;j<4;j++){
            int lo=x[0][j],hi=lo;
            for(int[] t:x){lo=Math.min(lo,t[j]);hi=Math.max(hi,t[j]);}
            for(int p=0;p<4;p++){
                z[p][j]=(x[p][j]-lo)/(double)Math.max(1,hi-lo);
                s[p]+=weights[g][j]*z[p][j];
            }
        }
        int best=0;
        for(int p=1;p<4;p++)if(s[p]>s[best])best=p;
        if(train){
            double total=0,count=0;
            for(int p=0;p<4;p++){
                s[p]=Math.exp(s[p]);total+=s[p];
                if(z[p][g]==0)count++;
            }
            for(int p=0;p<4;p++)for(int j=0;j<4;j++)
                weights[g][j]+=.15*((z[p][g]==0?1/count:0)-s[p]/total)*z[p][j];
        }
        return best;
    }
    static void run(boolean train,int start,int n) {
        int[] hits=new int[4],base=new int[4];
        for(int i=0;i<n;i++){
            Civilization w=new Civilization(start+i,i%3);
            for(int t=0;t<i%5;t++)w.enact((t+i)%4);
            int[][] x=new int[4][];
            for(int p=0;p<4;p++){
                int[] a=w.forecast(p);
                x[p]=new int[]{a[1],a[0],-(int)Math.round(100*Civilization.BUDGET[p][2]),a[2]};
            }
            for(int g=0;g<4;g++){
                int y=predict(x,g,train);
                int min=x[0][g];
                for(int[] a:x)min=Math.min(min,a[g]);
                if(x[y][g]==min)hits[g]++;
                if(x[0][g]==min)base[g]++;
            }
        }
        if(!train){
            System.out.println("Held-out worlds "+n+" | harm, poverty, education, lowest starters");
            System.out.println("Independence "+Arrays.toString(base));
            System.out.println("Trained      "+Arrays.toString(hits));
            if(hits[0]<=base[0]||hits[2]<=base[2])throw new AssertionError("No lift over fixed action");
        }
    }
    public static void main(String[] args) {
        run(true,20000,1200);
        for(double[] row:weights)System.out.println(Arrays.toString(row));
        run(false,40000,500);
    }
}

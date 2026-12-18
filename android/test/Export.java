package io.github.stepenkoanatoli.aidealai;

/** Write only pre-decision forecasts for preference data preparation. */
public final class Export {
    public static void main(String[] args) {
        System.out.print("[");
        for (int i=0;i<500;i++) {
            Civilization w=new Civilization(50000+i,i%3);
            for(int t=0;t<i%5;t++)w.enact((i+t)%4);
            if(i>0)System.out.println(",");
            System.out.print("{\"seed\":"+(50000+i)+",\"forecasts\":[");
            for(int p=0;p<4;p++){
                int[] f=w.forecast(p);
                if(p>0)System.out.print(",");
                System.out.printf("[%d,%d,%d,%d]",f[1],f[0],Math.round(100*Civilization.BUDGET[p][2]),f[2]);
            }
            System.out.print("]}");
        }
        System.out.println("]");
    }
}

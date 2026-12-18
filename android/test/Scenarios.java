package io.github.stepenkoanatoli.aidealai;

import java.util.Locale;

/** Same 100 starting seeds for every policy. Report person counts per year, not terminal stocks. */
public final class Scenarios {
    public static void main(String[] args) {
        System.out.println("scenario,policy,poor,harm,poorAmongLowest100,hungry,unemployed,sick,skillPercent,persistentPoor,arrears,missedCare,entered,escaped");
        for(int setting=3;setting<=6;setting++) for(int p=0;p<4;p++){
            double[] totals=new double[12];
            for(int seed=500;seed<600;seed++){
                Civilization w=new Civilization(seed,setting);
                for(int y=0;y<12;y++){
                    w.enact(p);
                    int[] actual=w.current().measures();
                    for(int i=0;i<actual.length;i++) totals[i]+=actual[i];
                }
            }
            System.out.print(Civilization.SETTINGS[setting]+","+Civilization.POLICY[p]);
            for(double v:totals)System.out.printf(Locale.ROOT,",%.2f",v/1200);
            System.out.println();
        }
    }
}

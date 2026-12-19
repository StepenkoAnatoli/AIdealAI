package io.github.stepenkoanatoli.aidealai;

import java.util.Locale;
import java.util.concurrent.CancellationException;
import java.util.function.BooleanSupplier;

/** Paired futures, all starting from the same immutable year. No model or real-world forecast. */
final class Horizon {
    static final int[] YEARS={1,10,50};
    static final int TRIALS=4;
    static final class Sample {
        long people,poor,children,poorChildren,hungry,missed;
        long[] population=new long[3],hardship=new long[3];
        double loss;
        int low=Integer.MAX_VALUE,high;
        void record(Civilization.State s){
            Generations g=s.generations;
            people+=g.count;poor+=s.poor;children+=g.children;poorChildren+=g.poorChildren;
            hungry+=s.hunger;missed+=s.missedCare;loss+=g.lost;
            for(int i=0;i<3;i++){population[i]+=g.size[i];hardship[i]+=s.hardship[i];}
            low=Math.min(low,g.count);high=Math.max(high,g.count);
        }
        static String rate(long a,long b){return b==0?"—":String.format(Locale.ROOT,"%.1f%%",100.*a/b);}
        String describe(){
            return "Population "+low+"–"+high+"  ·  Poverty "+rate(poor,people)+
                "\nChildren in poverty "+rate(poorChildren,children)+"  ·  Hungry "+rate(hungry,people)+
                "\nMissed care "+rate(missed,people)+" of residents"+
                "\nPoverty A / B / C   "+rate(hardship[0],population[0])+" / "+rate(hardship[1],population[1])+" / "+rate(hardship[2],population[2])+
                "\nAverage funds lost this year "+String.format(Locale.ROOT,"%.1f",loss/TRIALS);
        }
    }
    static String compare(Civilization world,int choice,BooleanSupplier stopped){
        if(world.current().generations==null)throw new IllegalArgumentException();
        int other=choice==0?1:0;
        Sample[][] samples=new Sample[3][4];
        for(Sample[] row:samples)for(int j=0;j<4;j++)row[j]=new Sample();
        for(int trial=0;trial<TRIALS;trial++)for(int j=0;j<4;j++){
            Civilization.State s=world.current();
            for(int y=0,k=0;y<50;y++){
                if(stopped.getAsBoolean())throw new CancellationException();
                s=world.project(s,j%2==0?choice:other,trial,y,j>=2);
                if(y+1==YEARS[k])samples[k++][j].record(s);
            }
        }
        StringBuilder text=new StringBuilder("Four paired runs from year "+world.year()+
            ". Rates pool residents across runs. Ranges show population. A dash means no denominator.\n\nStress reduces trade as trust falls and loses up to 15% of public funds. Repeated droughts reduce harvests further. These are invented assumptions. Compare policies within each setting.");
        for(int i=0;i<3;i++){
            text.append("\n\n+").append(YEARS[i]).append(i==0?" YEAR":" YEARS");
            for(int j=0;j<4;j++){
                text.append("\n\n").append(Civilization.POLICY[j%2==0?choice:other]).append(j>=2?" · Stress":" · Standard")
                    .append("\n").append(samples[i][j].describe());
            }
        }
        return text.toString();
    }
}

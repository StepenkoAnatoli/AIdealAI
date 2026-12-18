package io.github.stepenkoanatoli.aidealai;

/** Paired five-year projections. Every path holds one policy fixed.
 * Scores are average annual burdens per 100, lower is better. */
final class Outlook {
    static final int YEARS=5;
    final double[][] mean=new double[4][8], low=new double[4][8], high=new double[4][8];
    final double[][][] paths=new double[4][Civilization.TRIALS][8];

    static double[] burden(Civilization.State s) {
        if(!s.coupled) throw new IllegalArgumentException("Choose a linked world");
        double n=Math.max(1,s.people())/100.;
        double[] b={s.poor/n,s.harm/n,100.*s.trapped/Math.max(1,s.cohort()),s.hunger/n,s.unemployed/n,s.illness/n,
            100-s.skillSum/n,0};
        for(int k=0;k<7;k++) b[7]+=b[k]/7;
        return b;
    }
    Outlook(Civilization world) {
        for(int policy=0;policy<4;policy++){
            for(int trial=1;trial<=Civilization.TRIALS;trial++){
                Civilization.State state=world.current();
                double[] path=paths[policy][trial-1];
                for(int t=0;t<YEARS;t++){
                    state=world.project(state,policy,trial,t);
                    double[] b=burden(state);
                    for(int k=0;k<8;k++) path[k]+=b[k]/YEARS;
                }
                for(int k=0;k<8;k++){
                    mean[policy][k]+=path[k]/Civilization.TRIALS;
                    if(trial==1||path[k]<low[policy][k]) low[policy][k]=path[k];
                    if(trial==1||path[k]>high[policy][k]) high[policy][k]=path[k];
                }
            }
        }
    }
    int best(int goal) {
        int best=0;
        for(int i=1;i<4;i++) if(mean[i][goal]<mean[best][goal]) best=i;
        return best;
    }
    int wins(int a,int b,int goal) {
        int count=0;
        for(int t=0;t<Civilization.TRIALS;t++)
            if(paths[a][t][goal]<paths[b][t][goal]) count++;
        return count;
    }
}

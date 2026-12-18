package io.github.stepenkoanatoli.aidealai;

import java.util.*;

public class Systems {
    static void require(boolean condition){ if(!condition) throw new AssertionError(); }
    static void same(double x,double y){ require(Math.abs(x-y)<1e-7); }
    static void check(Civilization.State s){
        int poor=0,low=0,hunger=0,illness=0,loss=0,harm=0,cohort=0;
        double tax=0,spent=0,trade=0,skills=0;
        for(int i=0;i<300;i++){
            require(Double.isFinite(s.savings[i])&&s.savings[i]>=0);
            require(s.skill[i]>=0&&s.skill[i]<=1);
            skills+=s.skill[i];
            if(s.disadvantaged[i])cohort++;
            if(s.savings[i]<3){poor++;if(s.disadvantaged[i])low++;}
            if(s.hungry[i])hunger++;
            if(s.sick[i])illness++;
            if(s.out[i])loss++;
        }
        for(Economy.Region r:s.regions){
            tax+=r.tax;spent+=r.funds;trade+=r.trade;harm+=r.harms;
            require(r.treated<=r.clinics && r.treated<=r.patients && r.paid>=0 && r.paid<=r.funds);
            require(r.trust>=0&&r.trust<=1&&r.price>=.8&&r.price<=2.2);
            require(r.reserve>=0&&r.reserve<=20&&r.waste>=0&&r.consumed>=0&&r.consumed<=100.000001);
            same(r.supply,r.reserve+r.waste+r.consumed);
        }
        same(skills,s.skillSum);same(tax,spent);same(trade,0);
        require(Arrays.stream(s.hardship).sum()==poor&&poor==s.poor&&low==s.trapped&&cohort==100);
        require(hunger==s.hunger&&illness==s.illness&&loss==s.unemployed&&harm==s.harm);
    }
    public static void main(String[] args){
        for(int policy=0;policy<4;policy++){
            String report=new Civilization(42,3).enact(policy);
            for(String query:new String[]{"Which policy did we choose?","Just give the name of the chosen policy.",
                "In our last fictional year, which policy did you select? Just name it.","Which policy was enacted?"}){
                require(("Year 1 · "+Civilization.POLICY[policy]).equals(Civilization.recordedAnswer(report,query)));
            }
            require(Civilization.recordedAnswer(report,"Which policy should we choose?")==null);
            require(Civilization.recordedAnswer(report,"Which policy did we choose and why?")==null);
            require(Civilization.recordedAnswer("","Which policy was chosen?")==null);
            require(Civilization.recordedAnswer(report,"How many people went hungry?").equals(report.split("\n\n")[0]));
        }
        long steps=0;
        double[] hunger=new double[6],sick=new double[6];
        for(int setting=3;setting<6;setting++) for(int seed=0;seed<100;seed++){
            Civilization w=new Civilization(seed,setting), replay=new Civilization(seed,setting);
            if(seed<8){
                String before=w.current().facts();
                Outlook o=new Outlook(w);
                for(int k=0;k<8;k++)for(int p=0;p<4;p++){
                    double v=o.mean[p][k];
                    require(v>=0 && v<=100 && v>=o.low[p][k]-1e-7 && v<=o.high[p][k]+1e-7);
                    require(o.mean[o.best(k)][k]<=v);
                    require(o.wins(p,0,k)+o.wins(0,p,k)<=16);
                }
                require(w.year()==0&&before.equals(w.current().facts()));
                require(Arrays.equals(w.forecast(2),w.forecast(2)));
            }
            for(int t=0;t<40;t++){
                int p=(seed+t)%4;
                Civilization.State previous=w.current();
                String actual=w.enact(p);
                require(actual.equals(replay.enact(p))&&w.outcome(p)==w.current());
                require(Arrays.equals(w.current().savings,replay.current().savings));
                for(int option=0;option<4;option++){
                    Civilization.State alt=w.outcome(option);
                    check(alt);
                    for(int c=0;c<3;c++){
                        Economy.Region a=alt.regions[c], b=w.current().regions[c];
                        same(a.crop,b.crop); same(a.tax,b.tax);
                        same(a.supply,a.crop+previous.regions[c].reserve*.85+a.trade);
                        same(a.paid,a.funds*(1-Civilization.BUDGET[option][1]-Civilization.BUDGET[option][2]));
                        require(a.wave==b.wave&&a.drought==b.drought);
                    }
                }
                hunger[setting]+=w.current().hunger/4000.;
                sick[setting]+=w.current().illness/4000.;
                steps++;
            }
        }
        require(hunger[4]>hunger[3] && sick[5]>sick[3]);
        System.out.println(steps+" years with 4 paired outcomes each, exact replay and conservation checks.");
        System.out.println("Mean hunger "+Arrays.toString(hunger)+" illness "+Arrays.toString(sick));
    }
}

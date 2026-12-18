package io.github.stepenkoanatoli.aidealai;

import java.util.*;

public class Systems {
    static void require(boolean condition){ if(!condition) throw new AssertionError(); }
    static void same(double x,double y){ require(Math.abs(x-y)<1e-7); }
    static void check(Civilization.State s,Civilization.State prev){
        int chronic=0,entered=0,escaped=0,behind=0,missed=0;
        double cash=0;
        int poor=0,low=0,hunger=0,illness=0,loss=0,harm=0,cohort=0;
        double tax=0,spent=0,trade=0,skills=0;
        for(int i=0;i<300;i++){
            require(Double.isFinite(s.savings[i])&&s.savings[i]>=0);
            require(s.skill[i]>=0&&s.skill[i]<=1);
            skills+=s.skill[i];
            require(s.debt[i]>=0&&s.debt[i]<=6&&s.debt[i]*s.savings[i]==0);
            require(s.streak[i]==(s.savings[i]<3?prev.streak[i]+1:0));
            if(s.streak[i]>=3)chronic++;
            if(s.streak[i]==1)entered++;
            if(s.streak[i]==0&&prev.streak[i]>0)escaped++;
            if(s.debt[i]>0)behind++;
            cash+=prev.savings[i]*.94-1.04*prev.debt[i]-s.savings[i]+s.debt[i];
            if(s.disadvantaged[i])cohort++;
            if(s.savings[i]<3){poor++;if(s.disadvantaged[i])low++;}
            if(s.hungry[i])hunger++;
            if(s.sick[i])illness++;
            if(s.out[i])loss++;
        }
        for(Economy.Region r:s.regions){
            missed+=r.patients-r.treated;
            require(100-r.jobless<=r.jobs&&r.rent>0&&r.treated<=r.capacity);
            cash+=r.tax/.23*.77+r.paid-r.bills-r.consumed*r.price+r.writeOff;
            tax+=r.tax;spent+=r.funds;trade+=r.trade;harm+=r.harms;
            require(r.treated<=r.clinics && r.treated<=r.patients && r.paid>=0 && r.paid<=r.funds);
            require(r.trust>=0&&r.trust<=1&&r.price>=.8&&r.price<=2.2);
            require(r.reserve>=0&&r.reserve<=20&&r.waste>=0&&r.consumed>=0&&r.consumed<=100.000001);
            same(r.supply,r.reserve+r.waste+r.consumed);
        }
        same(cash,0);
        require(s.chronic==chronic&&s.entered==entered&&s.escaped==escaped);
        require(s.poor==prev.poor+entered-escaped&&s.behind==behind&&s.missedCare==missed);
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
        double[] net=new double[300];
        net[0]=net[16]=net[52]=10;
        Civilization.State family=new Civilization.State();
        Economy.shareIncome(net,family);
        same(family.savings[0],10);same(family.savings[17],2.75);same(family.savings[55],1.375);
        same(Arrays.stream(family.savings).sum(),30);
        for(int i:new int[]{-1,101}){
            try{new Civilization(0,6,i,50);throw new AssertionError();}catch(IllegalArgumentException expected){}
            try{new Civilization(0,6,50,i);throw new AssertionError();}catch(IllegalArgumentException expected){}
        }
        int benefit=0;
        double shipped=0;
        for(int i=0;i<80;i++){
            Civilization closed=new Civilization(i,4,0,20),open=new Civilization(i,4,100,20),treat=new Civilization(i,4,100,80);
            closed.enact(1);open.enact(1);treat.enact(1);
            benefit+=open.current().missedCare-treat.current().missedCare;
            for(int c=0;c<3;c++){
                Economy.Region a=closed.current().regions[c],b=open.current().regions[c],d=treat.current().regions[c];
                same(a.trade,0);same(a.crop,b.crop);same(b.trade,d.trade);
                same(b.funds,d.funds);require(d.prevention<b.prevention&&d.clinics>=b.clinics);
                shipped+=Math.abs(b.trade);
            }
        }
        require(benefit>0&&shipped>0);
        long steps=0;
        double[] hunger=new double[7],sick=new double[7];
        for(int setting=3;setting<7;setting++) for(int seed=0;seed<100;seed++){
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
                double[] saved=previous.savings.clone(),arrears=previous.debt.clone();
                String actual=w.enact(p);
                require(Arrays.equals(saved,previous.savings)&&Arrays.equals(arrears,previous.debt));
                require(actual.equals(replay.enact(p))&&w.outcome(p)==w.current());
                require(Arrays.equals(w.current().savings,replay.current().savings));
                for(int option=0;option<4;option++){
                    Civilization.State alt=w.outcome(option);
                    check(alt,previous);
                    for(int c=0;c<3;c++){
                        Economy.Region a=alt.regions[c], b=w.current().regions[c];
                        same(a.crop,b.crop); same(a.tax,b.tax);
                        same(a.supply,a.crop+previous.regions[c].reserve*.85+a.trade);
                        same(a.paid,a.funds*(1-Civilization.BUDGET[option][1]-Civilization.BUDGET[option][2]));
                        require(a.recession==b.recession&&a.jobs==b.jobs&&a.wave==b.wave&&a.drought==b.drought);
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

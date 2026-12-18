package io.github.stepenkoanatoli.aidealai;

import java.util.Random;

/** Annual stock and flow model for connected scenarios. All units are fictional.
 * A resident is a working-age adult with one annual food requirement.
 * Draw counts never depend on policy, household state or previous outcomes. */
final class Economy {
    static final int N=Civilization.N;
    static final class Region {
        double reserve=15, trust=.64, skills, price=1, crop, supply, trade, waste, consumed;
        double tax, funds, paid, clinics, capacity=13, prevention, rent=1, writeOff, bills;
        boolean recession;
        int jobs, behind;
        int hungry, sick, jobless, harms, treated, patients;
        boolean drought, wave;
    }
    static class Population {
        final Region[] regions={new Region(),new Region(),new Region()};
        final boolean[] sick=new boolean[N], hungry=new boolean[N], out=new boolean[N];
        int hunger, illness, unemployed, chronic, entered, escaped, behind, missedCare;
        final int[] streak=new int[N];
        final double[] debt=new double[N];
        double skillSum;
        boolean coupled;
        Generations generations;
        int people(){return generations==null?N:generations.count;}
        int countrySize(int i){return generations==null?100:generations.size[i];}
        int cohort(){return generations==null?100:generations.lowOrigin;}
        int skillPercent(){return (int)Math.round(100*skillSum/Math.max(1,people()));}
    }
    static void init(Civilization.State s,Random r) {
        s.coupled=true;
        for(int i=0;i<N;i++) {
            s.streak[i]=s.savings[i]<3?1:0;
            s.out[i]=r.nextDouble()<.19-.05*(i/100);
            s.sick[i]=r.nextDouble()<.08;
            s.hungry[i]=s.savings[i]<1.5;
            record(s,i);
        }
    }
    private static void record(Civilization.State s,int i) {
        Region reg=s.regions[i/100];
        if(s.hungry[i]) { reg.hungry++; s.hunger++; }
        if(s.sick[i]) { reg.sick++; s.illness++; }
        if(s.out[i]) { reg.jobless++; s.unemployed++; }
        reg.skills+=s.skill[i];
        s.skillSum+=s.skill[i];
    }
    private static double clamp(double x,double lo,double hi){return Math.max(lo,Math.min(hi,x));}

    // Each hundred adults live in 16 single, 18 two-adult and 12 four-adult homes.
    static int homeSize(int i){return i%100<16?1:i%100<52?2:4;}
    static void shareIncome(double[] net,Civilization.State s){
        for(int start=0;start<N;start+=homeSize(start)){
            int size=homeSize(start);
            double sum=0;
            for(int i=start;i<start+size;i++)sum+=net[i];
            for(int i=start;i<start+size;i++)s.savings[i]+=.45*net[i]+.55*sum/size;
        }
    }
    // Independent regional lotteries for work, treatment and food.
    private static int[] queue(Random r){
        int[] order=new int[N];
        for(int i=0;i<N;i++){
            int j=i/100*100+r.nextInt(i%100+1);
            order[i]=order[j];order[j]=i;
        }
        return order;
    }
    // Share only surplus above the current year's need.
    private static void harvest(Civilization.State prev,Civilization.State s,int setting,double openness,Random r) {
        double shortage=0,surplus=0;
        for(int c=0;c<3;c++) {
            Region old=prev.regions[c], reg=s.regions[c];
            reg.drought=r.nextDouble()<(setting==4?.42:.14)+(old.drought?.18:0);
            reg.wave=r.nextDouble()<(setting==5?.36:.085);
            reg.crop=(94+5*c+old.skills*.2)*(reg.drought?.60:1)*(.9+.2*r.nextDouble())
                *(1-.003*old.sick);
            reg.supply=reg.crop+.85*old.reserve;
            shortage+=Math.max(0,100-reg.supply);
            surplus+=Math.max(0,reg.supply-100);
        }
        double shipped=Math.min(shortage,surplus)*openness;
        for(Region reg:s.regions) {
            double diff=100-reg.supply;
            if(shipped>0) reg.trade=shipped*diff/(diff>0?shortage:surplus);
            reg.supply+=reg.trade;
            reg.price=clamp(100/reg.supply,.8,2.2);
        }
    }
    static Civilization.State advance(Civilization.State old,int setting,int policy,int trade,int care,Random r) {
        Civilization.State s=new Civilization.State();
        s.coupled=true;
        double[] budget=Civilization.BUDGET[policy];
        double pool=budget[0];
        harvest(old,s,setting,trade/100.,r);
        int[] hired=new int[3];
        double[] net=new double[N], recovery=new double[N];
        for(int c=0;c<3;c++){
            Region prev=old.regions[c], reg=s.regions[c];
            reg.recession=r.nextDouble()<(prev.recession?.55:.09);
            // Arrears weaken local demand. Hiring and rents respond with a lag.
            reg.jobs=(int)Math.round(clamp(94+.12*prev.skills-.22*prev.jobless-.09*prev.behind
                -(reg.recession?16:0)-(reg.drought?6:0),48,100));
            double target=(setting==6?1.62:1.02)+.003*(12-prev.jobless);
            reg.rent=.70*prev.rent+.30*target;
        }
        double[] weights=new double[N], claims=new double[3];
        double taxes=0,totalClaims=0;
        boolean[] hurt=new boolean[N], patient=new boolean[N];
        for(int i:queue(r)){
            int c=i/100;
            Region before=old.regions[c], reg=s.regions[c];
            s.disadvantaged[i]=old.disadvantaged[i];
            double layoff=.10+.32*(old.out[i]?1:0)+.16*(old.sick[i]?1:0)
                +.075*(old.hungry[i]?1:0)+.12*(reg.drought?1:0)+.07*(reg.wave?1:0)
                +.002*before.jobless-.14*old.skill[i]-.06*before.trust;
            s.out[i]=r.nextDouble()<clamp(layoff,.035,.91)||hired[c]>=reg.jobs;
            if(!s.out[i])hired[c]++;
            double wageShock=r.nextDouble();
            double income=s.out[i]?.55:(2.65+2.9*old.skill[i]+.95*wageShock)*(old.sick[i]?.70:1);
            double levy=.23*income;
            reg.tax+=levy;
            taxes+=levy;
            double claim=1+(old.savings[i]<3?2:0)+(s.out[i]?2:0)+(old.hungry[i]?1:0);
            claims[c]+=claim;
            totalClaims+=claim;
            s.savings[i]=old.savings[i]*.94;
            net[i]=income-levy;
            weights[i]=claim;
        }
        for(int c=0;c<3;c++){
            Region reg=s.regions[c];
            reg.funds=(1-pool)*reg.tax+pool*taxes*claims[c]/totalClaims;
            // Safety funds are split between prevention and treatment slots.
            double funding=reg.funds*budget[1]*care/100.;
            reg.prevention=reg.funds*budget[1]-funding;
            reg.capacity=.65*old.regions[c].capacity+.35*funding;
            reg.clinics=Math.min(reg.capacity,funding);
        }
        for(int i=0;i<N;i++){
            int c=i/100;
            Region reg=s.regions[c], before=old.regions[c];
            double grant=reg.funds*(1-budget[1]-budget[2])*weights[i]/claims[c];
            reg.paid+=grant;
            net[i]+=grant;
            double risk=(.045+.001*before.jobless+.05*(1-before.trust)+(old.hungry[i]?.07:0))
                /(1+reg.prevention*.05);
            hurt[i]=r.nextDouble()<risk;
            if(hurt[i]){ reg.harms++; s.harm++; }
            double illness=.055+.002*before.sick+(reg.wave?.24:0)+(old.sick[i]?.52:0)
                +(old.hungry[i]?.12:0)+(hurt[i]?.18:0);
            patient[i]=r.nextDouble()<clamp(illness,0,.97);
            if(patient[i])reg.patients++;
            recovery[i]=r.nextDouble();
        }
        shareIncome(net,s);
        for(int i:queue(r)){
            Region reg=s.regions[i/100];
            boolean treated=patient[i]&&reg.treated<(int)reg.clinics;
            if(treated)reg.treated++;
            if(patient[i]&&!treated)s.missedCare++;
            s.sick[i]=patient[i] && recovery[i]>=(treated?.78:.16);
        }
        for(int i:queue(r)){
            Region reg=s.regions[i/100];
            double cash=s.savings[i];
            double food=Math.min(Math.min(1,cash/reg.price),Math.max(0,reg.supply-reg.consumed));
            reg.consumed+=food;
            s.hungry[i]=food<.90;
            int size=homeSize(i);
            double bills=.94+reg.rent*(size==1?1.17:size==2?1:.91)+(s.sick[i]?.75:0)+(hurt[i]?1.20:0);
            reg.bills+=bills;
            double balance=cash-food*reg.price-bills-1.04*old.debt[i];
            s.savings[i]=Math.max(0,balance);
            s.debt[i]=clamp(-balance,0,6);
            reg.writeOff+=Math.max(0,-balance-6);
            if(balance<0){s.behind++;reg.behind++;}
            if(balance<3){
                s.streak[i]=old.streak[i]+1;
                if(s.streak[i]>=3)s.chronic++;
                if(old.streak[i]==0)s.entered++;
            } else if(old.streak[i]>0)s.escaped++;
            double learning=reg.funds*budget[2]/100*(s.sick[i]?.52:1)*(s.hungry[i]?.45:1);
            s.skill[i]=clamp(.97*old.skill[i]+(1-old.skill[i])*.44*learning,0,1);
            record(s,i);
            Civilization.measure(s,i);
        }
        for(int c=0;c<3;c++){
            Region reg=s.regions[c];
            reg.reserve=clamp(reg.supply-reg.consumed,0,20);
            reg.waste=Math.max(0,reg.supply-reg.consumed-reg.reserve);
            reg.trust=clamp(.72*old.regions[c].trust+.28*(.97-.006*reg.hungry
                -.012*reg.harms-.004*s.hardship[c]-.002*reg.jobless),0,1);
        }
        return s;
    }
}

package io.github.stepenkoanatoli.aidealai;

import java.util.*;

/** An optional open population. A family owns the balance sheet, people own skills.
 * All coefficients are fictional. Annual random shocks are keyed by stable IDs,
 * so a death in one path does not reassign everyone else's shocks. */
final class Generations {
    static final int SETTING=7;
    static final class Person {
        long id;
        int age;
        double skill;
        boolean sick,out,hurt,bornPoor,fromStart,newborn;
        int streak,waiting,missedSchool;
        Person(long id,int age,double skill){
            this.id=id;this.age=age;this.skill=skill;
        }
        Person older(){
            Person p=new Person(id,age+1,skill);
            p.bornPoor=bornPoor;p.fromStart=fromStart;p.streak=streak;
            p.sick=sick;p.out=out;p.waiting=waiting;p.missedSchool=missedSchool;
            return p;
        }
        boolean worker(){return age>=18&&age<66;}
    }
    static final class Home {
        final long id;
        final List<Person> people=new ArrayList<>();
        int country;
        double assets,income,claim;
        boolean hungry,crowded;
        Home(long id,int c,double a){this.id=id;country=c;assets=a;}
        int size(){return people.size();}
        boolean poor(){return assets<3*size();}
        boolean hasAdult(){
            for(Person p:people)if(p.age>=18)return true;
            return false;
        }
    }
    final List<Home> homes=new ArrayList<>();
    final int[] size=new int[3], workers=new int[3], inflow=new int[3], outflow=new int[3];
    int count,children,seniors,births,deaths,moved,poorChildren,firstAdults,escapedOrigin,lowOrigin;
    int birthsPoor,poorDeaths,workersTotal,graduated;
    double estate,moveCosts,interest,writeOff;
    double opening,income,expenses,closing;
    final double[] education={-1,-1,-1};
    final int[] housing={42,43,44},building=new int[3],families=new int[3],
        seats={14,18,21},students=new int[3],enrolled=new int[3],shared=new int[3];
    int displaced,waitingAgain,caregivers,schoolAge,inSchool;
    double lost; // Annual diversion before household and service allocations
    double pensionPool,pensions,careCost;
    private static double bound(double value,double low,double high){return Math.min(high,Math.max(low,value));}
    private static long mix(long z){
        z=(z^(z>>>30))*0xbf58476d1ce4e5b9L;
        z=(z^(z>>>27))*0x94d049bb133111ebL;
        return z^(z>>>31);
    }
    private static double draw(long seed,long id,int event){
        return (mix(seed^mix(id)^((long)event*0x9e3779b97f4a7c15L))>>>11)*0x1.0p-53;
    }
    /** Shared initial state, fixed policy, 25 years of matched shocks. No mutation. */
    static final class Path {
        final int policy,first;
        final int[] count=new int[25],poor=new int[25];
        int births,deaths,moves,children,poorChildren,population,above,adults,pupils,places,delays,sharedYears;
        Path(Civilization source,int policy){
            this.policy=policy;first=source.year()+1;
            Civilization.State step=source.current();
            for(int t=0;t<25;t++){
                step=source.project(step,policy,0,t);
                Generations g=step.generations;
                count[t]=g.count;poor[t]=step.poor;
                births+=g.births;deaths+=g.deaths;moves+=g.moved;
                children+=g.children;poorChildren+=g.poorChildren;
                pupils+=g.schoolAge;places+=g.inSchool;delays+=g.waitingAgain;sharedYears+=g.displaced;
                population=g.count;above=g.escapedOrigin;adults=g.firstAdults;
            }
        }
        int childRate(){return children==0?0:(int)Math.round(100.*poorChildren/children);}
    }

    static Civilization.State start(long seed){
        Civilization.State s=new Civilization.State();
        Generations g=new Generations();
        s.generations=g;s.coupled=true;
        Random r=new Random(seed);
        long id=1;
        for(int c=0;c<3;c++) for(int j=0;j<40;j++){
            int n=j<20?2:3;
            double assets=n*(.65+(3+3*c)*r.nextDouble());
            Home h=new Home(1000+c*40+j,c,assets);
            int parentAge=24+r.nextInt(42);
            for(int k=0;k<n;k++){
                int age=k==0?parentAge:k==2?r.nextInt(Math.min(18,parentAge-17)):
                    j<12?66+r.nextInt(18):j<20?r.nextInt(Math.min(18,parentAge-17)):parentAge-5+r.nextInt(10);
                Person p=new Person(id++,age,(.22+.10*c+.48*r.nextDouble())*Math.min(1,(age+1)/18.));
                p.fromStart=true;
                p.bornPoor=assets<3*n;p.streak=p.bornPoor?1:0;
                p.sick=r.nextDouble()<.075;p.out=p.worker()&&r.nextDouble()<.13;
                h.people.add(p);
            }
            h.hungry=assets/n<1.1;
            g.homes.add(h);
        }
        g.summarize(s);
        return s;
    }
    private void summarize(Civilization.State s){
        for(Home h:homes){
            int c=h.country;
            families[c]++;
            closing+=h.assets;
            Economy.Region reg=s.regions[c];
            for(Person p:h.people){
                count++;size[c]++;
                if(p.age<18){children++;if(h.poor())poorChildren++;}
                else if(!p.worker())seniors++;
                if(p.worker()){workers[c]++;workersTotal++;}
                if(p.bornPoor){
                    lowOrigin++;
                    if(h.poor())s.trapped++;
                    if(!p.fromStart&&p.age>=18){firstAdults++;if(!h.poor())escapedOrigin++;}
                }
                if(h.poor()){s.poor++;s.hardship[c]++;}
                if(p.streak>=3)s.chronic++;
                if(h.assets<0){s.behind++;reg.behind++;}
                if(h.hungry){s.hunger++;reg.hungry++;}
                if(p.sick){s.illness++;reg.sick++;}
                if(p.out){s.unemployed++;reg.jobless++;}
                if(p.hurt){s.harm++;reg.harms++;}
                reg.skills+=p.skill;s.skillSum+=p.skill;
            }
        }
    }
    private void demography(Generations prev,Civilization.State old,long seed){
        for(Home before:prev.homes){
            int c=before.country;
            double a=before.assets;
            opening+=a;
            if(a<0)interest-=.04*a;
            Home h=new Home(before.id,c,a<0?a*1.04:a);
            h.hungry=before.hungry;
            for(Person p:before.people){
                double hazard=.0007+.003*(p.sick?1:0)+.001*(before.hungry?1:0)
                    +.002*Math.min(4,p.waiting)+.009*Math.exp((p.age-60)/10.);
                if(p.age>=104||draw(seed,p.id,1)<hazard){
                    deaths++;if(before.poor())poorDeaths++;
                }else h.people.add(p.older());
            }
            // Survivors inherit jointly. An empty household exits with its net estate.
            if(h.size()==0){estate+=h.assets;continue;}
            // Young adults form their own home, taking a share of positive wealth.
            for(Iterator<Person> it=h.people.iterator();it.hasNext();){
                Person p=it.next();
                if(p.age==18)graduated++;
                if(p.age!=22||h.size()==1||draw(seed,p.id,2)>.72)continue;
                double grant=Math.max(0,h.assets)/h.size()*.65;
                Home child=new Home(mix(p.id+71237),c,grant);
                child.people.add(p);child.hungry=h.hungry;h.assets-=grant;
                it.remove();homes.add(child);
            }
            homes.add(h);
        }
        // A child-only home joins a household with an adult in its country when possible.
        Home[] foster=new Home[3];
        for(Home h:homes)if(h.hasAdult()&&(foster[h.country]==null||h.size()<foster[h.country].size()))foster[h.country]=h;
        for(Iterator<Home> it=homes.iterator();it.hasNext();){
            Home h=it.next(),host=foster[h.country];
            if(!h.hasAdult()&&host!=null){host.people.addAll(h.people);host.assets+=h.assets;it.remove();}
        }
        for(Home h:homes){
            int c=h.country, target=c;
            double best=attraction(prev,old,c);
            for(int d=0;d<3;d++){
                double score=attraction(prev,old,d);
                if(score>best){target=d;best=score;}
            }
            double gap=best-attraction(prev,old,c);
            if(target!=c&&draw(seed,h.id,3)<Math.min(.18,.009+.22*gap)*(h.assets<0?.3:1)){
                h.country=target;outflow[c]+=h.size();inflow[target]+=h.size();moved+=h.size();
                double cost=.32*h.size();moveCosts+=cost;h.assets-=cost;
            }
            int n=h.size();
            for(int i=0;i<n;i++){
                Person p=h.people.get(i);
                if(p.age<21||p.age>40||p.sick)continue;
                double fertility=.061*(h.hungry?.65:1)*Math.min(1.,420./Math.max(1,prev.count));
                if(draw(seed,p.id,4)<fertility){
                    Person baby=new Person(mix(seed^p.id^0x51e33a9bL),0,.01);
                    baby.newborn=true;baby.bornPoor=h.poor();
                    h.people.add(baby);births++;if(baby.bornPoor)birthsPoor++;
                }
            }
        }
    }
    private static double attraction(Generations prev,Civilization.State old,int c){
        Economy.Region r=old.regions[c];
        return -.32*prev.shared[c]/Math.max(1.,prev.families[c])+.35*r.trust-.4*r.rent-1.*r.jobless/Math.max(1,prev.workers[c])-.7*r.hungry/Math.max(1,prev.size[c]);
    }
    static Civilization.State advance(Civilization.State old,int policy,int trade,int care,long seed){
        return advance(old,policy,trade,care,seed,false);
    }
    static Civilization.State advance(Civilization.State old,int policy,int trade,int care,long seed,boolean stress){
        Civilization.State s=new Civilization.State();
        Generations g=new Generations(),prev=old.generations;
        s.generations=g;s.coupled=true;
        g.demography(prev,old,seed);
        int[] pop=new int[3],staff=new int[3],hired=new int[3],units=new int[3];
        for(Home h:g.homes){
            pop[h.country]+=h.size();
            units[h.country]++;
            for(Person p:h.people){
                if(p.worker())staff[h.country]++;
                if(p.age>=5&&p.age<18){g.students[h.country]++;g.schoolAge++;}
            }
        }
        double[] budget=Civilization.BUDGET[policy],claims=new double[3];
        double need=0,extra=0,taxes=0,totalClaims=0;
        for(int c=0;c<3;c++){
            Economy.Region r=s.regions[c],last=old.regions[c];
            r.wave=draw(seed,c,5)<.12;
            r.drought=draw(seed,c,6)<(last.drought?.35:.16);
            r.recession=draw(seed,c,7)<(last.recession?.55:.105);
            // Construction responds to vacancies with a one-year completion delay.
            g.housing[c]=Math.max(1,prev.housing[c]+prev.building[c]-(draw(seed,c,18)<.24?1:0));
            double pressure=units[c]/(double)g.housing[c];
            g.building[c]=Math.min(r.recession?1:4,Math.max(0,(int)Math.ceil((units[c]*1.06-g.housing[c])*.35)));
            r.rent=.72*last.rent+.28*bound(.92+.94*(pressure-.95)+.14*(pop[c]/100.-1),.65,2);
            // Staff and classrooms adjust slowly to last year's school spending.
            g.seats[c]=prev.education[c]<0?prev.seats[c]:Math.max(0,(int)Math.round(
                .73*prev.seats[c]+.27*(prev.students[c]*.45+prev.education[c]*.66)));
            double skill=last.skills/Math.max(1,prev.size[c]);
            r.jobs=(int)Math.round(Math.max(0,(.50*staff[c]+32+6*skill-.12*last.behind)*(r.recession?.76:1)));
            r.crop=staff[c]*(1.28+.44*skill)*(.92+.16*draw(seed,c,8))*(r.drought?.63:1);
            if(stress&&last.drought&&r.drought)r.crop*=.85;
            r.supply=r.crop+.85*last.reserve;
            need+=Math.max(0,pop[c]-r.supply);
            extra+=Math.max(0,r.supply-pop[c]);
        }
        double flow=Math.min(need,extra)*trade/100.;
        if(stress){
            double trust=0;
            for(Economy.Region r:old.regions)trust+=r.trust/3;
            flow*=.5+.5*trust;
        }
        for(int c=0;c<3;c++){
            Economy.Region r=s.regions[c];
            double delta=pop[c]-r.supply;
            if(flow>0)r.trade=flow*delta/(delta>0?need:extra);
            r.supply+=r.trade;
            r.price=bound(pop[c]/Math.max(.1,r.supply),.8,2.2);
        }
        // Sort fresh objects only. Separate household queues avoid permanent priority.
        g.homes.sort(Comparator.comparingDouble(h->draw(seed,h.id,9)));
        for(Home h:g.homes){
            int c=h.country;
            Economy.Region r=s.regions[c];
            h.crowded=--units[c]>=g.housing[c];
            if(h.crowded){g.shared[c]++;g.displaced++;}
            int dependents=0,adults=0;
            for(Person p:h.people){
                if(p.age<5||p.waiting>=2)dependents++;
                if(p.worker())adults++;
                else if(p.age>=66&&!p.sick&&p.age<80)dependents--;
            }
            boolean caring=dependents>0&&adults>0;
            h.claim=h.size()*(h.poor()?2:1);
            for(Person p:h.people){
                boolean prior=p.out;
                p.out=p.worker()&&(hired[c]>=r.jobs||draw(seed,p.id,10)<bound(
                    .14+(prior?.21:0)+(p.sick?.18:0)+(h.hungry?.09:0)-.14*p.skill,.025,.92));
                if(p.worker()&&!p.out)hired[c]++;
                double wage=!p.worker()?0:p.out?.48:(4.5+3.1*p.skill+draw(seed,p.id,11))*(p.sick?.73:1);
                if(caring&&p.worker()&&!p.out){
                    double reduction=wage*Math.min(.4,.18*dependents/adults);
                    g.careCost+=reduction;wage-=reduction;g.caregivers++;
                }
                if(p.out||!p.worker())h.claim+=1.5;
                g.income+=wage;h.income+=.77*wage;r.tax+=.23*wage;taxes+=.23*wage;
            }
            claims[c]+=h.claim;totalClaims+=h.claim;
        }
        for(int c=0;c<3;c++){
            Economy.Region r=s.regions[c];
            r.funds=(1-budget[0])*r.tax+budget[0]*taxes*claims[c]/Math.max(1,totalClaims);
            if(stress){
                double diversion=r.funds*.15*(1-old.regions[c].trust);
                r.funds-=diversion;g.lost+=diversion;
            }
            g.education[c]=r.funds*budget[2];
            double health=r.funds*budget[1]*care/100.;
            r.capacity=.65*old.regions[c].capacity+.35*health;
            r.clinics=Math.min(r.capacity,health);r.prevention=r.funds*budget[1]-health;
        }
        // Fund pensions from transfers, without creating additional money.
        int[] seniorsByCountry=new int[3];
        for(Home h:g.homes)for(Person p:h.people)if(p.age>=66)seniorsByCountry[h.country]++;
        double[] pension=new double[3];
        for(int c=0;c<3;c++)if(seniorsByCountry[c]>0){
            pension[c]=.19*s.regions[c].funds*(1-budget[1]-budget[2]);
            g.pensionPool+=pension[c];
        }
        g.homes.sort(Comparator.comparingDouble(h->draw(seed,h.id,12)));
        for(Home h:g.homes){
            Economy.Region r=s.regions[h.country];
            for(Person p:h.people){
                p.hurt=draw(seed,p.id,13)<(.056+(h.poor()?.035:0))/(1+.045*r.prevention);
                boolean patient=draw(seed,p.id,14)<.045+(p.age>=66?.11:0)+(r.wave?.18:0)
                    +(p.sick?.48:0)+(h.hungry?.105:0)+(p.hurt?.12:0)+(h.crowded?.06:0)+Math.min(.22,p.waiting*.06);
                boolean treated=patient&&r.treated<(int)r.clinics;
                if(patient)r.patients++;
                if(treated)r.treated++;
                else if(patient)s.missedCare++;
                p.waiting=patient&&!treated?p.waiting+1:0;
                if(p.waiting>=2)g.waitingAgain++;
                p.sick=patient&&draw(seed,p.id,15)>(treated?.78:.16);
            }
        }
        // School places are allocated separately from food and employment.
        g.homes.sort(Comparator.comparingDouble(h->draw(seed,h.id,19)));
        for(Home h:g.homes)for(Person p:h.people)if(p.age>=5&&p.age<18){
            if(g.enrolled[h.country]<g.seats[h.country]&&draw(seed,p.id,20)>(p.sick?.18:.01)+(h.crowded?.05:0)){
                g.enrolled[h.country]++;g.inSchool++;p.missedSchool=0;
            }else p.missedSchool++;
        }else p.missedSchool=0;
        g.homes.sort(Comparator.comparingDouble(h->draw(seed,h.id,16)));
        for(Home h:g.homes){
            int c=h.country;
            Economy.Region r=s.regions[c];
            double grant=(r.funds*(1-budget[1]-budget[2])-pension[c])*h.claim/claims[c];
            for(Person p:h.people)if(p.age>=66){
                double benefit=pension[c]/seniorsByCountry[c];grant+=benefit;g.pensions+=benefit;
            }
            r.paid+=grant;
            double cash=h.income+grant+Math.max(0,h.assets);
            double food=Math.min(Math.min(cash/r.price,h.size()),Math.max(0,r.supply-r.consumed));
            h.hungry=food<.9*h.size();r.consumed+=food;
            double bills=(.91+r.rent*(.72+.53/h.size())*(h.crowded?.82:1))*h.size();
            for(Person p:h.people)bills+=(p.sick?.72:0)+(p.hurt?.94:0);
            r.bills+=bills;g.expenses+=bills+food*r.price;
            h.assets+=h.income+grant-bills-food*r.price;
            double loss=Math.max(0,-6*h.size()-h.assets);
            h.assets+=loss;r.writeOff+=loss;g.writeOff+=loss;
            for(Person p:h.people){
                if(h.poor()){
                    if(p.streak==0&&!p.newborn)s.entered++;
                    p.streak++;
                }else{
                    if(p.streak>0)s.escaped++;
                    p.streak=0;
                }
                double learning=r.funds*budget[2]/pop[c]*(h.hungry?.42:1)*(p.sick?.58:1)*(h.poor()?.74:1);
                if(p.missedSchool>0)learning*=p.missedSchool==1?.3:.12;
                double rate=p.age<5?.09:p.age<18?.32:p.age<66?.21:.05;
                p.skill=bound(.985*p.skill+(1-p.skill)*rate*learning,0,1);
            }
        }
        g.summarize(s);
        for(int c=0;c<3;c++){
            Economy.Region r=s.regions[c];
            r.reserve=bound(r.supply-r.consumed,0,20);
            r.waste=Math.max(0,r.supply-r.consumed-r.reserve);
            r.trust=bound(.73*old.regions[c].trust+.27*(.98-(.55*r.hungry+1.15*r.harms+.36*s.hardship[c]+.2*r.jobless)/Math.max(1,pop[c])),0,1);
        }
        return s;
    }
}

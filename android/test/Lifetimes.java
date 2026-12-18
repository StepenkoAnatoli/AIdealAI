package io.github.stepenkoanatoli.aidealai;

import java.util.*;

public class Lifetimes {
    static void require(boolean b){if(!b)throw new AssertionError();}
    static void equal(double a,double b){require(Math.abs(a-b)<1e-6);}
    static void check(Civilization.State old,Civilization.State s,int policy){
        Generations g=s.generations;
        require(g.count==old.people()+g.births-g.deaths);
        require(g.count==g.workersTotal+g.children+g.seniors);
        require(s.unemployed<=g.workersTotal&&s.poor<=g.count&&s.trapped<=g.lowOrigin);
        require(g.poorChildren<=s.poor&&g.escapedOrigin<=g.firstAdults);
        require(g.birthsPoor<=g.births);
        require(Arrays.stream(s.hardship).sum()==s.poor);
        equal(g.pensions,g.pensionPool);
        require(g.pensions>=0&&g.careCost>=0&&g.waitingAgain<=s.missedCare);
        require(g.caregivers<=g.workersTotal-s.unemployed);
        require(Arrays.stream(g.families).sum()==g.homes.size()&&Arrays.stream(g.shared).sum()==g.displaced);
        require(Arrays.stream(g.enrolled).sum()==g.inSchool&&Arrays.stream(g.students).sum()==g.schoolAge);
        require(g.inSchool<=g.schoolAge&&g.schoolAge<=g.children);
        double tax=0,funds=0,paid=0,trade=0;
        int missed=0;
        for(int c=0;c<3;c++){
            Economy.Region r=s.regions[c];
            require(g.shared[c]==Math.max(0,g.families[c]-g.housing[c]));
            require(g.enrolled[c]<=Math.min(g.students[c],g.seats[c]));
            int planned=old.generations.housing[c]+old.generations.building[c];
            require(g.housing[c]==planned||g.housing[c]==planned-1);
            require(g.size[c]>=0&&g.workers[c]<=g.size[c]&&r.jobless<=g.workers[c]);
            require(g.workers[c]-r.jobless<=r.jobs);
            require(r.consumed<=g.size[c]+1e-6&&r.treated<=r.clinics&&r.treated<=r.patients);
            equal(r.supply,r.crop+.85*old.regions[c].reserve+r.trade);
            equal(r.supply,r.consumed+r.reserve+r.waste);
            equal(r.paid,r.funds*(1-Civilization.BUDGET[policy][1]-Civilization.BUDGET[policy][2]));
            tax+=r.tax;funds+=r.funds;trade+=r.trade;paid+=r.paid;
            missed+=r.patients-r.treated;
        }
        equal(tax,funds);equal(tax,g.income*.23);equal(trade,0);
        equal(g.opening,old.generations.closing);
        equal(g.closing,g.opening-g.interest-g.estate-g.moveCosts+g.income-tax+paid-g.expenses+g.writeOff);
        require(s.missedCare==missed);
        require(Arrays.stream(g.inflow).sum()==g.moved&&Arrays.stream(g.outflow).sum()==g.moved);
        Set<Long> ids=new HashSet<>();
        int child=0,poorBorn=0;
        for(Generations.Home h:g.homes){
            require(h.size()>0&&h.assets>=-6*h.size()-1e-6);
            for(Generations.Person p:h.people){
                require(ids.add(p.id)&&p.age>=0&&p.age<=104&&p.skill>=0&&p.skill<=1);
                require(!p.out||p.worker());require((p.streak>0)==h.poor());
                if(p.newborn&&h.poor())poorBorn++;
                if(p.age<18)child++;
            }
        }
        require(s.poor==old.poor-g.poorDeaths+poorBorn+s.entered-s.escaped);
        require(ids.size()==g.count&&child==g.children);
    }
    public static void main(String[] args){
        System.out.println("policy,years,meanPopulation,births,deaths,moves,poorChildren,children,escapedOrigin,adultsBornPoor");
        int seeds=args.length==0?30:Integer.parseInt(args[0]);
        for(int policy=0;policy<4;policy++){
            long births=0,deaths=0,moves=0,poorChildren=0,children=0,escaped=0,adults=0,pop=0;
            for(int seed=0;seed<seeds;seed++){
                Civilization w=new Civilization(seed,7);
                require(w.current().people()==300);
                Generations.Path expected=new Generations.Path(w,policy);
                require(w.year()==0);
                for(int t=0;t<50;t++){
                    Civilization.State before=w.current();
                    String snapshot=before.facts();
                    if(t==0&&seed<2){
                        Outlook outlook=new Outlook(w);
                        for(double[] row:outlook.mean)for(double v:row)require(v>=0&&v<=100);
                        require(w.year()==0&&before.facts().equals(snapshot));
                    }
                    String report=w.enact(policy);
                    require(report.contains("Fictional results for "+w.current().people()+" people"));
                    require(before.facts().equals(snapshot));
                    Generations g=w.current().generations;
                    if(t<25)require(expected.count[t]==g.count&&expected.poor[t]==w.current().poor);
                    if(t==24)require(expected.above==g.escapedOrigin&&expected.adults==g.firstAdults);
                    for(int p=0;p<4;p++){
                        Civilization.State alt=w.outcome(p);
                        check(before,alt,p);
                        require(alt.generations.births==g.births&&alt.generations.deaths==g.deaths&&alt.generations.moved==g.moved);
                        for(int c=0;c<3;c++){
                            equal(w.current().regions[c].crop,alt.regions[c].crop);
                            equal(w.current().regions[c].tax,alt.regions[c].tax);
                        }
                    }
                    births+=g.births;deaths+=g.deaths;moves+=g.moved;pop+=g.count;
                    children+=g.children;poorChildren+=g.poorChildren;
                    if(t==49){escaped+=g.escapedOrigin;adults+=g.firstAdults;}
                }
                if(seed<3){
                    Civilization replica=new Civilization(seed,7);
                    for(int t=0;t<50;t++)replica.enact(policy);
                    require(replica.current().facts().equals(w.current().facts()));
                }
            }
            require(births>0&&deaths>0&&moves>0&&adults>0);
            System.out.printf(Locale.ROOT,"%s,%d,%.2f,%d,%d,%d,%d,%d,%d,%d%n",Civilization.POLICY[policy],seeds*50,pop/(seeds*50.),births,deaths,moves,poorChildren,children,escaped,adults);
        }
    }
}

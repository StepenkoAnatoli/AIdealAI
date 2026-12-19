package io.github.stepenkoanatoli.aidealai;
import java.util.concurrent.CancellationException;

public class Futures {
    static void require(boolean yes){if(!yes)throw new AssertionError();}
    public static void main(String[] args){
        Civilization sim=new Civilization(848,Generations.SETTING);
        String initial=sim.current().facts();
        String report=Horizon.compare(sim,1,()->false);
        require(report.equals(Horizon.compare(sim,1,()->false)));
        require(initial.equals(sim.current().facts())&&sim.year()==0);
        require(report.contains("+50 YEARS")&&!report.contains("NaN"));
        try{Horizon.compare(sim,0,()->true);throw new AssertionError();}
        catch(CancellationException expected){}
        double losses=0;
        for(int trial=0;trial<12;trial++)for(int policy=0;policy<4;policy++){
            Civilization.State s=sim.current();
            for(int y=0;y<50;y++){
                s=sim.project(s,policy,trial,y,true);
                double net=0,flow=0;
                for(Economy.Region r:s.regions){
                    require(r.trust>=0&&r.trust<=1&&r.funds>=0&&r.supply>=-1e-8);
                    net+=r.tax-r.funds;flow+=r.trade;
                }
                require(Math.abs(flow)<1e-7&&Math.abs(net-s.generations.lost)<1e-7);
                require(s.poor<=s.generations.count&&s.generations.poorChildren<=s.generations.children);
                losses+=s.generations.lost;
            }
        }
        require(losses>0);
        System.out.println("2400 stress years, balanced trade and budgets, replay and cancellation passed.");
    }
}

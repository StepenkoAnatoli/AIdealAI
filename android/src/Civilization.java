package io.github.stepenkoanatoli.aidealai;

import java.util.Arrays;
import java.util.Random;

/** Fictional, deliberately inspectable assumptions. One step is one simulated year. */
final class Civilization {
    static final String[] POLICY = {"Independent countries", "One federation", "Joint safety pact", "Education compact"};
    // Fraction pooled across countries, fraction of budget for safety, fraction for education.
    // The remainder provides income support. No policy has access to real people or systems.
    static final double[][] BUDGET = {{0,.30,.25},{1,.30,.25},{.6,.65,.15},{.6,.15,.60}};
    static final int N = 300, TRIALS = 16;
    private final long seed;
    static final String[] SETTINGS={"River valley","Early industry","Open schools","Trading coast","Dry frontier","Clinic surge","Rent squeeze","Generations"};
    static final String[] DESCRIPTIONS={
        "Unequal savings and a shock in one country each year.",
        "An invented industrial transition. Higher output, a larger shock and less access to education.",
        "A shared education program gives everyone the same head start in skills.",
        "Harvests, trade and jobs connect three countries. Can they share a bad year?",
        "Frequent droughts strain grain stores. Rising prices can leave people hungry even when food is available.",
        "Repeated waves of illness stretch clinics. Missed work changes future incomes and tax revenue.",
        "Rents rise over several years. Can households share earnings and clear unpaid bills before the next recession?",
        "Follow families as children grow up, adults move for work and older people retire. Can children born poor leave poverty?"};
    final int setting,trade,care;
    private int year;
    private State state;
    private State[] alternatives;
    int year() { return year; }
    State current() { return state; }
    State outcome(int policy) { return alternatives[policy]; }


    static final class State extends Economy.Population {
        int[] measures(){
            return coupled?new int[]{poor,harm,trapped,hunger,unemployed,illness,skillPercent(),chronic,behind,missedCare,entered,escaped}:new int[]{poor,harm,trapped};
        }
        final double[] savings = new double[N], skill = new double[N];
        final boolean[] disadvantaged = new boolean[N];
        int harm, poor, trapped;
        final int[] hardship = new int[3];
        String cohortName(){
            return generations==null?"the 100 lowest starters":"the "+cohort()+" born or initially poor";
        }
        String familyFacts(){
            Generations g=generations;
            return g==null?"":", children "+g.children+", children in poverty "+g.poorChildren+
                ", retired "+g.seniors+", births "+g.births+", deaths "+g.deaths+", moved countries "+g.moved+
                ", attending school "+g.inSchool+" of "+g.schoolAge+", sharing housing "+g.displaced+", repeat care delays "+g.waitingAgain+
                ", now above poverty among adults born poor during this run "+g.escapedOrigin+" of "+g.firstAdults;
        }
        String facts() {
            return "harm incidents " + harm + ", in poverty " + poor + ", still poor among " +cohortName()+" " + trapped+familyFacts()
                + ", poverty by country " + Arrays.toString(hardship)
                +(coupled?", hungry "+hunger+", unemployed "+unemployed+", sick "+illness+", average skill "+skillPercent()+"%, poor for 3+ periods "+chronic+", behind on bills "+behind+", missed care "+missedCare+", entered poverty "+entered+", escaped poverty "+escaped:"");
        }
    }

    // State is read-only once a year has been computed. A batch publishes only when complete.
    Civilization(Civilization source){
        seed=source.seed;setting=source.setting;care=source.care;trade=source.trade;
        year=source.year;state=source.state;alternatives=source.alternatives;
    }
    Civilization(long seed) { this(seed,0); }
    Civilization(long seed,int setting) {this(seed,setting,65,50);}
    Civilization(long seed,int setting,int trade,int care){
        if(trade<0||trade>100||care<0||care>100)throw new IllegalArgumentException("Invalid share");
        this.trade=trade;
        this.care=care;
        if(setting<0 || setting>=SETTINGS.length)throw new IllegalArgumentException("Invalid world");
        this.setting=setting;
        this.seed = seed;
        if(setting==Generations.SETTING){state=Generations.start(seed);return;}
        state = new State();
        Random r = new Random(seed);
        for (int i=0; i<N; i++) {
            state.savings[i] = 1 + (2 + 6*(i/100))*r.nextDouble();
            state.skill[i] = .10 + .40*r.nextDouble() + .11*(i/100);
            if(setting==1)state.skill[i]*=.65;
            if(setting==2)state.skill[i]=.55;
        }
        double[] sorted = state.savings.clone();
        Arrays.sort(sorted);
        for (int i=0; i<N; i++) {
            state.disadvantaged[i] = state.savings[i] <= sorted[99];
            measure(state, i);
        }
        if(setting>=3) Economy.init(state,r);
    }
    static void measure(State s, int i) {
        if (s.savings[i] < 3) {
            s.poor++;
            s.hardship[i/100]++;
            if (s.disadvantaged[i]) s.trapped++;
        }
    }
    State project(State start,int policy,int trial,int offset) {
        return project(start,policy,trial,offset,false);
    }
    State project(State start,int policy,int trial,int offset,boolean stress) {
        if(stress&&start.generations==null)throw new IllegalArgumentException();
        if(!start.coupled || trial<0 || offset<0) throw new IllegalArgumentException();
        long draw=seed+1000003L*(year+1+offset)+7919L*trial;
        if(setting==Generations.SETTING)return Generations.advance(start,policy,trade,care,draw,stress);
        return Economy.advance(start,setting,policy,trade,care,new Random(draw));
    }
    private State step(int policy, int trial) {
        if(state.coupled) return project(state,policy,trial,0);
        double[] budget = BUDGET[policy];
        Random r = new Random(seed + 1000003L * (year+1) + 7919L * trial);
        State next = new State();
        double[] local = new double[3], incomes = new double[N];
        int[] need = new int[3];
        double total = 0;
        for (int i=0; i<N; i++) {
            int c = i/100;
            next.disadvantaged[i] = state.disadvantaged[i];
            incomes[i] = 1.5 + 3.2*state.skill[i] + .07*state.savings[i] + 1.7*r.nextDouble();
            if(setting==1)incomes[i]*=1.16;
            local[c] += .23*incomes[i];
            total += .23*incomes[i];
            if (state.savings[i] < 3) need[c]++;
        }
        int shock = r.nextInt(3);
        for (int i=0; i<N; i++) {
            int c = i/100;
            double funds = local[c]*(1-budget[0]) + total*budget[0]*(50+need[c])/(150.0+state.poor);
            double services = funds/100;
            double grants = funds*(1-budget[1]-budget[2]);
            double support = need[c] == 0 ? grants/100 : state.savings[i]<3 ? grants/need[c] : 0;
            double safety = services*budget[1];
            double risk = (.105 + (c==shock?.06:0))/(1+3*safety);
            boolean hurt = r.nextDouble() < risk;
            if (hurt) next.harm++;
            next.savings[i] = Math.max(0,state.savings[i] + .77*incomes[i] + support
                - 3.2 - (c==shock?(setting==1?1.5:.85):0) - (hurt?2:0));
            next.skill[i] = Math.min(1, state.skill[i] + .26*services*budget[2]);
            measure(next,i);
        }
        return next;
    }
    String status() {
        return (setting==0?"":SETTINGS[setting]+" · "+DESCRIPTIONS[setting]+"\n")+"Year " + year + "  ·  "+state.people()+" people in three countries\n" + state.poor
            + " in poverty  ·  " + state.trapped + " of "+state.cohortName()+" are poor.";
    }
    int[] forecast(int p) {
        int[] sums=new int[state.measures().length];
        for (int j=1; j<=TRIALS; j++) {
            int[] row=step(p,j).measures();
            for(int k=0;k<sums.length;k++) sums[k]+=row[k];
        }
        for(int k=0;k<sums.length;k++) sums[k]=Math.round((float)sums[k]/TRIALS);
        return sums;
    }
    String ballot(String goal) {
        StringBuilder b = new StringBuilder("Goal: " + goal + "\n" + status()
            + "\nChoose a policy for next year. Forecasts are averages of 16 fictional trials. "
            + "Lower harm and poverty are better. More education investment improves future earnings.\n");
        for (int p=0; p<4; p++) {
            int[] prediction=forecast(p);
            b.append((char)('A'+p)).append(". ").append(POLICY[p]).append(" | shared budget ")
             .append(Math.round(100*BUDGET[p][0])).append("% | education ").append(Math.round(100*BUDGET[p][2]))
             .append("% | harm ").append(prediction[1]).append(" | poverty ")
             .append(prediction[0]).append(state.generations==null?" | poor among lowest starters ":" | still poor in low-origin cohort ")
             .append(prediction[2]);
            if(state.coupled) b.append(" | hungry ").append(prediction[3]).append(" | jobless ").append(prediction[4])
                .append(" | sick ").append(prediction[5]).append(" | average skill % ").append(prediction[6]);
            b.append("\n");
        }
        return b.toString();
    }
    // Return only facts attached to this conversation. Keep open-ended and
    // counterfactual questions on the model path, with the record accessible.
    static String recordedAnswer(String report,String question) {
        if(report.isEmpty()) return null;
        String q=question.toLowerCase(java.util.Locale.ROOT).trim().replaceAll("\\s+"," ")
            .replaceFirst("^(in (our |the )?(last |latest |most recent )?(fictional |simulated )?year,? )?","")
            .replaceFirst("[.?!]?( just (give |tell me )?(the )?(name it|name|policy name)( only)?)?[.?!]*$","");
        boolean policy=q.matches("(what|which) (policy|option|plan) (did (we|i|you|the ai) (choose|select|pick|enact)|was (chosen|selected|picked|enacted))( (this|last) year)?")
            ||q.matches("(just )?(give|tell me|show me) (the )?(name of (the )?)?(chosen|selected|enacted) (policy|option|plan)")
            ||q.matches("what did (we|you|i|the ai) (choose|select|pick|enact)");
        boolean counts=q.matches("how many (people |residents )?(were|are|went) (hungry|poor|in poverty|sick|out of work|unemployed)( (this|last) year)?")
            ||q.matches("(show|give) (me )?(the )?(world|simulation|yearly) (results|record)");
        if(!policy&&!counts)return null;
        if(counts&&!report.contains(", hungry ")&&q.matches(".*(hungry|sick|out of work|unemployed).*"))return null;
        String actual=report.split("\n\n",2)[0];
        for(String line:actual.split("\n")) {
            if(!line.matches("Year [0-9]+ · .+"))continue;
            for(String name:POLICY) if(line.endsWith(" · "+name))return policy?line:actual;
        }
        return null;
    }
    String enact(int policy) {
        if (policy < 0 || policy >= 4) throw new IllegalArgumentException("Unknown simulated policy");
        // Trial zero is hidden until after the vote. Identical shocks in all alternatives.
        State[] outcomes = new State[4];
        for (int i=0;i<4;i++) outcomes[i]=step(i,0);
        alternatives=outcomes;
        state=outcomes[policy];
        year++;
        StringBuilder report = new StringBuilder("Year " + year + " · " + POLICY[policy] + "\n"
            + "Fictional results for "+state.people()+" people\n" + state.facts() + ".\n\nSame year under other rules");
        for (int p=0;p<4;p++) if (p!=policy) {
            report.append("\n").append(POLICY[p]).append(" · ").append(outcomes[p].harm)
                .append(" harms, ").append(outcomes[p].poor).append(" poor, ")
                .append(outcomes[p].trapped).append(state.generations==null?" poor among lowest starters":" still poor in low-origin cohort");
            if(state.coupled) report.append(", hungry ").append(outcomes[p].hunger)
                .append(", jobless ").append(outcomes[p].unemployed).append(", sick ").append(outcomes[p].illness)
                .append(", skill ").append(outcomes[p].skillPercent()).append("%, behind on bills ").append(outcomes[p].behind)
                .append(", missed care ").append(outcomes[p].missedCare).append(", persistently poor ").append(outcomes[p].chronic);
        }
        if (policy != 0) {
            for (int c=0;c<3;c++) {
                int extra=state.hardship[c]-outcomes[0].hardship[c];
                if (extra>0) report.append("\nCountry ").append(c+1).append(" had ").append(extra)
                    .append(" more people in poverty than under independence.");
            }
        }
        return report.toString();
    }
}

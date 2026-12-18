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
    static final String[] SETTINGS={"River valley","Early industry","Open schools"};
    static final String[] DESCRIPTIONS={
        "Unequal savings and a shock in one country each year.",
        "An invented industrial transition. Higher output, a larger shock and less access to education.",
        "A shared education program gives everyone the same head start in skills."};
    final int setting;
    private int year;
    private State state;
    private State[] alternatives;
    int year() { return year; }
    State current() { return state; }
    State outcome(int policy) { return alternatives[policy]; }


    static final class State {
        final double[] savings = new double[N], skill = new double[N];
        final boolean[] disadvantaged = new boolean[N];
        int harm, poor, trapped;
        final int[] hardship = new int[3];
        String facts() {
            return "harm incidents " + harm + ", in poverty " + poor + ", still poor among the 100 lowest starters " + trapped
                + ", poverty by country " + Arrays.toString(hardship);
        }
    }

    Civilization(long seed) { this(seed,0); }
    Civilization(long seed,int setting) {
        if(setting<0 || setting>=SETTINGS.length)throw new IllegalArgumentException("Invalid world");
        this.setting=setting;
        this.seed = seed;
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
    }
    private static void measure(State s, int i) {
        if (s.savings[i] < 3) {
            s.poor++;
            s.hardship[i/100]++;
            if (s.disadvantaged[i]) s.trapped++;
        }
    }
    private State step(int policy, int trial) {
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
        return (setting==0?"":SETTINGS[setting]+" · "+DESCRIPTIONS[setting]+"\n")+"Year " + year + "  ·  300 people in three countries\n" + state.poor
            + " in poverty  ·  " + state.trapped + " of the 100 who started with least are poor.";
    }
    int[] forecast(int p) {
        int harm=0, poor=0, trapped=0;
        for (int j=1; j<=TRIALS; j++) {
            State s=step(p,j);
            harm+=s.harm; poor+=s.poor; trapped+=s.trapped;
        }
        return new int[]{Math.round((float)poor/TRIALS),Math.round((float)harm/TRIALS),Math.round((float)trapped/TRIALS)};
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
             .append(prediction[0]).append(" | poor among lowest starters ")
             .append(prediction[2]).append("\n");
        }
        return b.toString();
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
            + "Fictional results for 300 people\n" + state.facts() + ".\n\nSame year under other rules");
        for (int p=0;p<4;p++) if (p!=policy) {
            report.append("\n").append(POLICY[p]).append(" · ").append(outcomes[p].harm)
                .append(" harms, ").append(outcomes[p].poor).append(" poor, ")
                .append(outcomes[p].trapped).append(" poor among lowest starters");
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

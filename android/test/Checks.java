package io.github.stepenkoanatoli.aidal;


/** Run without a network, model file or Android SDK. */
public final class Checks {
    static void check(boolean ok) { if(!ok) throw new AssertionError(); }
    public static void main(String[] args) throws Exception {
        for (int seed=0;seed<100;seed++) {
            Civilization a=new Civilization(seed),b=new Civilization(seed);
            for (int year=0;year<10;year++) {
                String before=a.status();
                String ballot=a.ballot("Equality");
                check(ballot.equals(a.ballot("Equality")) && a.status().equals(before));
                int policy=(year+seed)%4;
                String actual=a.enact(policy);
                check(actual.equals(b.enact(policy)) && actual.startsWith("Year "+(year+1)));
                for(String name:Civilization.POLICY) check(actual.contains(name));
            }
        }
        Civilization c=new Civilization(42);
        try { c.enact(4); throw new AssertionError("invalid policy"); } catch(IllegalArgumentException expected) {}
        String r=c.enact(2);
        check(r.contains("harm incidents 17, in poverty 133") && r.contains("23 harms, 113 poor"));
        System.out.println("1,000 world steps checked for deterministic replay, forecasts without mutation and four alternatives.");
    }
}

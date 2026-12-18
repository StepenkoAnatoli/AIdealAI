package io.github.stepenkoanatoli.aidealai;

import java.io.File;
import java.util.concurrent.CancellationException;

public final class Exercise {
    public static void main(String[] args) {
        try (LocalAI ai = new LocalAI(new File(args[0]), 4)) {
            System.out.println("Parameters " + ai.parameters);
            for (String q : new String[]{"Do we have free will if some of us are born poor?",
                    "Could uniting all countries stop violence?", "My fictional town is called Luma. Reply OK.",
                    "What did I call my fictional town?"}) {
                long start = System.nanoTime();
                String reply = ai.answer(q, x->{}, ()->false, 42);
                System.out.println(q + " => " + reply);
                System.out.printf("%d tokens in %.2fs%n",ai.tokens,(System.nanoTime()-start)/1e9);
            }
            ai.clear();
            Civilization c = new Civilization(42);
            for (String goal : new String[]{"Prioritize reducing violence this year.", "Prioritize education for the future."}) {
                int vote=ai.choose(c.ballot(goal), ()->false);
                System.out.println(goal+" => "+Civilization.POLICY[vote]);
                ai.world=c.enact(vote);
                System.out.println(ai.world);
            }
            System.out.println(ai.answer("In our last fictional year, which policy did you select? Just name it.",x->{},()->false,42));
            try {
                ai.answer("test cancellation", x->{}, ()->true, 42);
                throw new AssertionError("ignored stop");
            } catch (CancellationException ok) { System.out.println("Stop handled"); }
        }
    }
}

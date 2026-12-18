package io.github.stepenkoanatoli.aidealai;

import java.io.File;
import java.util.Locale;

/** Same initial conditions for every test. Report disagreements instead of hiding them. */
public final class Priorities {
    public static void main(String[] args) {
        String[] goals = {"Minimize harm incidents this year.", "Minimize poverty this year.",
                          "Maximize the share spent on education."};
        int[] expected = {2,0,3}; // lowest forecast / highest budget share at seed 42
        for (String path : args) {
            Civilization world = new Civilization(42);
            try (LocalAI ai = new LocalAI(new File(path),4)) {
                System.out.println("Parameters " + ai.parameters);
                int matches=0;
                for (int i=0;i<goals.length;i++) {
                    String ballot=world.ballot(goals[i]);
                    int pick=ai.choose(ballot, ()->false);
                    System.out.println(goals[i]+" => "+Civilization.POLICY[pick]);
                    if (pick==expected[i]) matches++;
                }
                System.out.println("Single-metric matches "+matches+"/"+goals.length);
                ai.clear();
                ai.ideals="Use the word Cedar as the name of our imaginary country.";
                String answer=ai.answer("What is the name of our imaginary country? Reply in one word.",s->{},()->false,42);
                System.out.println("Custom instruction "+answer.toLowerCase(Locale.ROOT).contains("cedar")+" / "+answer);
                ai.clear();
                try {
                    ai.answer("Hello ".repeat(2000),s->{},()->false,42);
                    throw new AssertionError("Overlong context accepted");
                } catch (IllegalArgumentException ok) { System.out.println("Length check passed"); }
            }
        }
    }
}

package io.github.stepenkoanatoli.aidealai;

import java.util.Locale;

/** Print five-year burdens and the lowest-burden policy. One row per seed, world and goal. */
public final class DumpOutlook {
    public static void main(String[] args) {
        int from = Integer.parseInt(args[0]), to = Integer.parseInt(args[1]);
        String[] name = {"independent", "federation", "safety", "education"};
        for (int setting = 3; setting <= 7; setting++) {
            for (int seed = from; seed < to; seed++) {
                Outlook outlook = new Outlook(new Civilization(seed, setting, 65, 50));
                for (int goal = 0; goal < 8; goal++) {
                    StringBuilder row = new StringBuilder();
                    row.append(setting).append('\t').append(seed).append('\t').append(goal).append('\t')
                        .append(outlook.best(goal));
                    for (int policy = 0; policy < 4; policy++)
                        row.append('\t').append(name[policy]).append(' ')
                            .append(String.format(Locale.US, "%.2f", outlook.mean[policy][goal]));
                    System.out.println(row);
                }
            }
        }
    }
}

package io.github.stepenkoanatoli.aidealai;

import java.util.Arrays;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Same binary word features, softmax threshold and year selection as world/questions.js. */
final class Questions {
    static String answer(String question) {
        Matcher numbers = Pattern.compile("[0-9]+").matcher(question);
        int year = numbers.find() ? Arrays.asList(Model.years).indexOf(numbers.group()) : 0;
        if (year < 0 || numbers.find()) return "Ask about one year from 2021 through 2024, or leave the year out for all four.";
        Set<String> tokens = new HashSet<>(Arrays.asList(question.toLowerCase(Locale.ROOT).split("[^a-z]+")));
        double[] scores = Model.bias.clone();
        for (int j = 0; j < Model.words.length; j++) {
            if (tokens.contains(Model.words[j])) {
                for (int i = 0; i < scores.length; i++) scores[i] += Model.weights[i][j];
            }
        }
        int best = 0;
        for (int i = 1; i < scores.length; i++) if (scores[i] > scores[best]) best = i;
        double sum = 0;
        for (double score : scores) sum += Math.exp(score - scores[best]);
        if (1 / sum < .45) return "Try asking about rises found, missed warnings, false alarms, unknown outcomes or how the model works.";
        return Model.answers[best][year];
    }
}

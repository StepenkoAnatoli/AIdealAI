package io.github.stepenkoanatoli.aidal;

import java.util.*;
import java.util.regex.*;

/**
 * Word-based goal reader. Multinomial naive Bayes over words, word pairs and
 * four-letter pieces of words, learned from the English examples in
 * adapter/train.tsv and adapter/dev.tsv (embedded in GoalExamples). It needs
 * no language model, and is how the app reads a goal.
 */
final class GoalWords {
    static final String[] LABELS={"Poverty","Safety","Opportunity","Hunger","Jobs","Health","Education","Balance"};
    private static final double ALPHA=1;
    private static final Pattern WORD=Pattern.compile("[a-z']+");
    private static final Map<String,double[]> LOG=new HashMap<>();
    static { fit(GoalExamples.DATA.split("\n")); }

    static List<String> tokens(String text){
        List<String> words=new ArrayList<>();
        Matcher m=WORD.matcher(text.toLowerCase(Locale.ROOT));
        while(m.find()) words.add(m.group());
        List<String> out=new ArrayList<>(words);
        for(int i=1;i<words.size();i++) out.add(words.get(i-1)+" "+words.get(i));
        for(String w:words){
            String t="<"+w+">";
            for(int i=0;i+4<=t.length();i++) out.add(t.substring(i,i+4));
        }
        return out;
    }
    private static void fit(String[] lines){
        Map<String,double[]> counts=new HashMap<>();
        double[] totals=new double[8];
        for(String line:lines){
            String[] f=line.split("\t",2);
            int label=Integer.parseInt(f[0]);
            for(String t:tokens(f[1])){
                counts.computeIfAbsent(t,k->new double[8])[label]++;
                totals[label]++;
            }
        }
        int size=counts.size();
        for(Map.Entry<String,double[]> e:counts.entrySet()){
            double[] log=new double[8];
            for(int k=0;k<8;k++) log[k]=Math.log((e.getValue()[k]+ALPHA)/(totals[k]+ALPHA*size));
            LOG.put(e.getKey(),log);
        }
    }
    /** Summed log probabilities per label, or null when no known piece of text was found. */
    static double[] scores(String goal){
        double[] s=new double[8];
        boolean known=false;
        for(String t:new LinkedHashSet<>(tokens(goal))){
            double[] log=LOG.get(t);
            if(log==null) continue;
            known=true;
            for(int k=0;k<8;k++) s[k]+=log[k];
        }
        return known?s:null;
    }
    static int best(double[] scores) {
        int best=0;
        for(int k=1;k<8;k++) if(scores[k]>scores[best]) best=k;
        return best;
    }
}

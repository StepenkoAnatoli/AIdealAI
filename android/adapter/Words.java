package io.github.stepenkoanatoli.aidealai;

import java.nio.file.*;
import java.util.*;

/** Adds the word reader to recorded adapter predictions. Run from android/. */
public class Words {
    public static void main(String[] args) throws Exception {
        List<String> test=Files.readAllLines(Paths.get("adapter/test.tsv"));
        List<String> recorded=Files.readAllLines(Paths.get("adapter/predictions.csv"));
        System.out.println("id,expected,frozen,adapted,close,words,combined");
        int adapted=0,words=0,combined=0;
        for(int i=1;i<recorded.size();i++){
            String[] f=recorded.get(i).split(",");
            String goal=test.get(i-1).split("\t",2)[1];
            double[] s=GoalWords.scores(goal);
            int w=s==null?-1:GoalAdapter.best(s);
            int a=Integer.parseInt(f[3]);
            int c=Boolean.parseBoolean(f[4])&&w>=0?w:a;
            int e=Integer.parseInt(f[1]);
            if(a==e)adapted++; if(w==e)words++; if(c==e)combined++;
            System.out.println(recorded.get(i)+","+w+","+c);
        }
        System.err.println("Adapter "+adapted+", words "+words+", combined "+combined+" of "+(recorded.size()-1));
    }
}

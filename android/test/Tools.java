package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.nio.file.*;
import java.util.*;

public class Tools {
    static void require(boolean ok){if(!ok)throw new AssertionError();}
    static void check(String query,String expected){
        String got=Reasoning.answer(query);
        if(got==null||!got.endsWith(expected))throw new AssertionError(query+" -> "+got);
    }
    public static void main(String[] args)throws Exception{
        require("לילה טוב".equals(Conversation.translate("Translate good night into Hebrew.")));
        require("hello / peace / goodbye".equals(Conversation.translate("איך אומרים שלום באנגלית?")));
        require(Conversation.translate("Translate this long message into Hebrew.")==null);
        require(Conversation.local("מה נשמע?",Collections.emptyList()).startsWith("שלום"));
        require(Conversation.local("What did I just ask?",Collections.singletonList(new String[]{"One","Two"})).equals("One"));
        require(Conversation.local("What did I just ask about wind?",Collections.emptyList())==null);
        require(Reasoning.answer("from 20% to 25%").contains("5 percentage points. Relative change: 25%"));
        require(Reasoning.answer("מ-30% ל-15%").contains("-15 נקודות אחוז"));
        require(Reasoning.answer("from 0% to 3%").contains("undefined"));
        require(Reasoning.answer("from 2% to 4% because of tax?")==null);
        check("How much is 35 percent of 80?","28");
        check("כמה זה 25% מ-80?","20");
        check("כמה זה 7 כפול 8?","56");
        check("3 out of 12","25%");
        check("200 with 15% off","170");
        check("3/0","undefined.");
        check("I spent 3 of my 20 coins. Can I afford an item costing 18?","No. You need 1 more.");
        check("I had 80 dollars and spent 31. Can I spend 47 more?","Yes. You would have 2 left.");
        check("I spent 4.5 out of 16.5. Can I afford 12?","Yes. You would have 0 left.");
        check("10 - 2 * (3+1)","= 2");
        check("-(4+2)","-6");
        check("Mia is older than Kay. Kay is older than Ada. Who is the youngest?","Mia > Kay > Ada");
        for(String bad:new String[]{"2 + wet","look up 3+1","4 -","200 minus 10 apples","3 * (1+4","01/","2..4","13 100","()",""})
            require(Reasoning.answer(bad)==null);
        for(int a=1;a<40;a++)for(int b=1;b<30;b++){
            check(a+" + "+b+" * 12","= "+(a+12*b));
            check("כמה זה "+a+" ועוד "+b+"?","= "+(a+b));
            check(a+"% of "+b*100,"= "+(a*b));
        }
        Knowledge k=new Knowledge(new FileInputStream("build/lessons.bin"));
        require(k.lessons.size()==188&&k.sections.size()==2039);
        require(k.search("zzzxqxy").isEmpty());
        for(String q:new String[]{"עוני","אבטלה","המוח","בינה מלאכותית","gravity","opportunity cost"}){
            List<Knowledge.Section> found=k.search(q);
            require(!found.isEmpty());System.out.println(q+" -> "+found.get(0).title);
        }
        int top=0,three=0,n=0;
        for(String line:Files.readAllLines(Paths.get("build/queries.tsv"))){
            String[] pair=line.split("\t");n++;
            int i=0;
            for(Knowledge.Section s:k.search(pair[0])){
                if(Arrays.stream(pair).skip(1).anyMatch(x->s.id.endsWith("/"+x)||s.id.equals(x))){
                    if(i==0)top++;if(i<3)three++;break;
                }
                i++;
            }
        }
        System.out.println("Mobile hybrid search "+top+"/"+n+" first, "+three+"/"+n+" in top three");
        require(n==80&&top>=48&&three>=65);
    }
}

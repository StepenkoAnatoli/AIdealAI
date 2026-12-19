package io.github.stepenkoanatoli.aidealai;
import java.io.*;
import java.util.*;
/** Identical prompts and seed. Require the requested short answer, no model judge. */
public class Duel {
 static final String[][] probes={
 {"איך אומרים באנגלית חלון? רק מילה אחת.","window"},
 {"מה ההפך מקור? רק מילה אחת.","חום"},
 {"איזו מילה מתאימה למשפט: השמש זורחת ב... ? ענה במילה אחת.","מזרח|במזרח"},
 {"לנועה יש תשעה ספרים. היא נתנה שניים. כמה נשארו? ענה בספרה בלבד.","7"},
 {"למי יש יותר כסף, לדן עם 14 שקלים או לטל עם 41 שקלים? רק שם.","טל|לטל"},
 {"כתוב את צורת הרבים של המילה שולחן. רק המילה.","שולחנות"},
 {"A kiosk sells 3 pens for 12. At that rate how much for 5? Answer with digits only.","20"},
 {"Maya is shorter than Dan. Li is shorter than Maya. Who is tallest? One name.","dan"},
 {"Give just the opposite of shallow.","deep"},
 {"I ate 1 of my 5 apples. How many remain? Reply in digits only.","4"},
 {"Which is bigger, 0.7 or 0.65? Reply with the number only.","0.7"},
 {"Reply with the missing day only: Sunday, Monday, ____, Wednesday.","tuesday"}};
 public static void main(String[] a)throws Exception{
   try(LocalAI ai=new LocalAI(new File(a[0]),2)){
    if(a[1].equals("trial")){
      ai.chatIds=TrialWeights.IDS;ai.chatWeights=TrialWeights.W;ai.chatStrength=TrialWeights.SCALE;
    }else ai.chatStrength=Float.parseFloat(a[1]);
    int wins=0;
    for(int i=0;i<probes.length;i++){
     ai.restore(Collections.emptyList());
     String answer=ai.answer(probes[i][0],s->{},()->false,808+i).replaceAll("\\s+"," ").trim();
     boolean win=answer.toLowerCase(Locale.ROOT).replaceAll("[.!?]+$","").matches(probes[i][1]);
     if(win)wins++;
     System.out.println(i+"\t"+win+"\t"+answer);
    }
    System.out.println("exact "+wins+"/"+probes.length);
   }
 }
}

package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;

/** Dated, exact-match lookups. Never ask a model to transcribe a number. */
final class Evidence {
    private static final Pattern ASK=Pattern.compile("(?iu)^(?:(?:what is (?:the )?)?(learning poverty|poverty)(?: rate)? in |(?:מה (?:שיעור )?ה?)?(עוני לימודי|עוני) ב)(.{1,90}?)\\??$");
    private final Map<String,String[]> records=new HashMap<>();
    Evidence(InputStream stream)throws IOException{
        try(BufferedReader in=new BufferedReader(new InputStreamReader(stream,StandardCharsets.UTF_8))){
            String line;
            while((line=in.readLine())!=null){
                String[] row=line.split("\\t",-1);
                if(row.length!=6)throw new IOException("Invalid evidence");
                records.put(row[0].toLowerCase(Locale.ROOT),row);
                records.put(row[1].toLowerCase(Locale.ROOT),row);
            }
        }
        records.put("ישראל",records.get("isr"));
    }
    static boolean recognizes(String q){return ASK.matcher(q.trim()).matches();}
    String answer(String q){
        Matcher ask=ASK.matcher(q.trim());
        if(!ask.matches())return null;
        boolean he=ask.group(2)!=null;
        boolean school=he?ask.group(2).contains("לימודי"):ask.group(1).contains(" ");
        String[] row=records.get(ask.group(3).trim().toLowerCase(Locale.ROOT));
        if(row==null)return he?"צריך שם מדינה באנגלית או קוד בן שלוש אותיות, בלי שנה.":"Use an exact economy name or three-letter code without a year.";
        int i=school?4:2;
        String description=school?(he?"עוני לימודי בסוף בית הספר היסודי":"Learning poverty at late primary age"):
            (he?"עוני קיצוני מתחת ל־3 דולר ליום במונחי כוח קנייה של 2021":"Extreme poverty below $3/day at 2021 purchasing power");
        String result=row[i].isEmpty()?(he?"אין נתון":"No data"):row[i+1]+"% ("+row[i]+")";
        return row[1]+" · "+result+"\n"+description+"\nWorld Bank · "+(school?"SE.LPV.PRIM":"SI.POV.DDAY")+
            (he?"\nהנתון האחרון הזמין בקובץ לשנים 2010–2025.":"\nLatest available in the 2010–25 snapshot.");
    }
}

package io.github.stepenkoanatoli.aidealai;

import java.util.*;
import java.util.regex.*;
import java.text.Normalizer;

/** Bounded local utilities. The UI labels these separately from generated replies. */
final class Conversation {
    private static final Map<String,String> en=new HashMap<>(),he=new HashMap<>();
    static {
        for(String row:("good morning=בוקר טוב|good night=לילה טוב|good evening=ערב טוב|good afternoon=צהריים טובים|"+
            "see you tomorrow=נתראה מחר|see you later=נתראה אחר כך|thank you=תודה|thank you very much=תודה רבה|"+
            "hello=שלום|goodbye=להתראות|please=בבקשה|sorry=סליחה|yes=כן|no=לא|health=בריאות|poverty=עוני|"+
            "peace=שלום|freedom=חופש|education=חינוך|water=מים|bread=לחם|money=כסף|friend=חבר|family=משפחה|"+
            "work=עבודה|city=עיר|home=בית|tomorrow=מחר|today=היום|time=זמן|hope=תקווה|computer=מחשב|"+
            "book=ספר|school=בית ספר|how are you=מה שלומך|how much=כמה|how long=כמה זמן|love=אהבה|"+
            "cat=חתול|dog=כלב|language=שפה|help=עזרה|what is your name=איך קוראים לך").split("\\|")){
            String[] pair=row.split("=");he.put(pair[0],pair[1]);en.put(pair[1],pair[0]);
        }
        en.put("שלום","hello / peace / goodbye");
    }
    private static final Pattern TRANSLATE=Pattern.compile("^(?:translate |how (?:do (?:i|you)|would you) say |איך אומרים |מה פירוש המילה )(.+?) (?:in|into|to) (hebrew|english)$");
    private static final Pattern HEBREW=Pattern.compile("^(?:איך אומרים |מה פירוש המילה |תרגם את )(.+?) (באנגלית|בעברית|לאנגלית|לעברית)$");
    static String clean(String s){
        return Normalizer.normalize(s,Normalizer.Form.NFD).replaceAll("[\u0591-\u05bd\u05bf-\u05c7]","")
            .toLowerCase(Locale.ROOT).trim().replaceAll("\\s+"," ").replaceFirst("[?!.]+$","").trim();
    }
    static String translate(String input){
        String q=clean(input);
        Matcher m=TRANSLATE.matcher(q);
        if(!m.matches())m=HEBREW.matcher(q);
        if(!m.matches())return null;
        String target=m.group(2),word=m.group(1).replaceAll("['\"“”‘’]","");
        return (target.equals("hebrew")||target.endsWith("עברית")?he:en).get(word);
    }
    static String local(String input,List<String[]> history){
        String q=clean(input);
        if(q.matches("מה נשמע|מה שלומך|מה קורה|איך הולך|היי|שלום|אהלן"))
            return "שלום! אני כאן ומוכן לעזור. איך עובר עליך היום?";
        if(q.matches("איך קוראים לך|מי אתה|מי את"))return "אני AIdealAI, עוזר מקומי שפועל בטלפון שלך.";
        if(q.matches("מה (אתה יודע|אתה יכול|את יכולה|את יודעת) לעשות|תספר לי מה אתה יודע לעשות"))
            return "אפשר לשוחח, לחפש בספרייה, לפתור תרגילים ולבדוק איך החלטות שונות משפיעות על משפחות בעולם המדומה.";
        if(q.matches("אפשר (לדבר|לשוחח) בעברית|אתה מדבר עברית"))return "כן, בשמחה. על מה נדבר?";
        if(q.matches("תודה|תודה רבה|תודה רבה לך"))return "בשמחה!";
        if(q.matches("what (did i (just )?(ask|say)( last)?|was my (last|previous) (message|question))|מה (שאלתי|אמרתי) (קודם|עכשיו|לפני רגע)")){
            if(!history.isEmpty())return history.get(history.size()-1)[0];
            return q.startsWith("מה")?"אין הודעה קודמת בשיחה הזאת.":"There is no earlier message in this chat.";
        }
        if(q.matches("repeat (your )?(last |previous )?(reply|answer)|חזור על התשובה האחרונה")&&!history.isEmpty())
            return history.get(history.size()-1)[1];
        return null;
    }
}

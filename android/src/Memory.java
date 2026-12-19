package io.github.stepenkoanatoli.aidealai;

import java.util.*;
import java.util.regex.*;

/** User-authored notes. No model reply can create, overwrite or remove one. */
final class Memory {
    static final int LIMIT=128;
    final LinkedHashMap<String,String> saved=new LinkedHashMap<>();
    static final Pattern SAVE=Pattern.compile("(?iu)^(?:(?:please\\s+)?remember(?: that)?|תזכור|זכור)\\s+(.+)$");
    private static final Pattern FACT=Pattern.compile("(?iu)^(?:actually[, ]+|correction[, ]+)?(?:my |our )?([\\p{L}\\p{N} '\\-]{1,42}?)(?:\\s*=\\s*| is (?:called |named )?| are )(.+)$");
    private static final Pattern QUERY=Pattern.compile("(?iu)^(?:(?:what(?: is|'s| are)|do you remember|remind me of|tell me) (?:my|our) |what (?:did i (?:call|name) my |was my ))([\\p{L}\\p{N} '\\-]{1,42})$");
    static String key(String text){
        String k=text.toLowerCase(Locale.ROOT).trim().replaceAll("\\s+"," ").replace("favourite","favorite");
        if(k.equals("פרויקט")||k.equals("שם הפרויקט"))return "project";
        if(k.equals("כלב"))return "dog";
        if(k.equals("חתול"))return "cat";
        if(k.equals("שפה"))return "language";
        if(k.equals("שם"))return "name";
        if(k.equals("עיר"))return "city";
        if(k.equals("city")||k.equals("town")||k.equals("home city"))return "city";
        if(k.equals("project name"))return "project";
        return k.replaceFirst("^(dog|cat|pet|puppy)(?:'s)? name$","$1");
    }
    static String[] parse(String text,boolean explicit){
        String s=text.replace('’','\'').trim().replaceAll("\\s+"," ").replaceFirst("[.]$","");
        if(s.endsWith("?")||s.length()>240)return null;
        s=s.replaceFirst("^(?:בעצם|תיקון)[, ]+","");
        s=s.replaceFirst("(?iu)^(?:actually|correction)[, :]+","");
        if(s.startsWith("עברתי לגור ב"))return pair("city",s.substring("עברתי לגור ב".length()));
        if(s.matches("(?iu)^i (?:just |recently )?moved to .+"))return pair("city",s.replaceFirst("(?iu)^i (?:just |recently )?moved to ",""));
        if(s.startsWith("שקוראים לי "))s=s.substring(1);
        if(s.startsWith("שאני גר"))s=s.substring(1);
        Matcher hebrew=Pattern.compile("^ש?ה?(פרויקט|כלב|חתול|שפה|עיר|שם) שלי (?:נקרא |הוא |היא |זה )(.+)$").matcher(s);
        if(hebrew.matches())return pair(hebrew.group(1),hebrew.group(2));
        if(s.startsWith("קוראים לי "))return pair("name",s.substring("קוראים לי ".length()));
        if(s.startsWith("השם שלי הוא "))return pair("name",s.substring("השם שלי הוא ".length()));
        if(s.matches("^אני גרה? ב.+"))return pair("city",s.replaceFirst("^אני גרה? ב",""));
        if(s.matches("(?iu)^i live in .+"))return pair("city",s.substring(10));
        if(s.matches("(?iu)^(please )?call me .+"))return pair("name",s.replaceFirst("(?iu)^(please )?call me ",""));
        if(!explicit&&!s.matches("(?iu)^(?:(?:actually|correction)[, ]+)?(?:my|our) .*"))return null;
        Matcher m=FACT.matcher(s);
        if(!m.matches())return null;
        return pair(m.group(1),m.group(2));
    }
    private static String[] pair(String k,String v){
        k=key(k);v=v.trim();
        if(k.isEmpty()||k.length()>42||v.length()>180||v.isEmpty()||v.contains("<|")||
            k.matches(".*\\b(password|passcode|pin|token|secret|api key|credit card|סיסמה)\\b.*"))return null;
        return new String[]{k,v};
    }
    boolean save(String[] pair){
        if(pair==null||(!saved.containsKey(pair[0])&&saved.size()>=LIMIT))return false;
        saved.remove(pair[0]);saved.put(pair[0],pair[1]);return true;
    }
    static String query(String text){
        String s=text.trim().replace('’','\'').replaceFirst("[?!.]+$","").toLowerCase(Locale.ROOT);
        Matcher he=Pattern.compile("^(?:מה|מהו|מהי|איך קוראים ל)(?: שם)? ?ה?(כלב|חתול|פרויקט|שפה|עיר|שם) שלי$").matcher(s);
        if(he.matches())return key(he.group(1));
        if(s.equals("מה שמי")||s.equals("איך קוראים לי")||s.equals("מה השם שלי"))return "name";
        if(s.matches("(?:לאן עברתי|איפה אני גרה? עכשיו|באיזו עיר אני גרה?)"))return "city";
        if(s.matches("where (?:did i move to|do i live now)|what city do i live in"))return "city";
        if(s.equals("איפה אני גר")||s.equals("איפה אני גרה"))return "city";
        if(s.matches("where (?:do i|did i say i) live|which (?:city|town) did i say i live in"))return "city";
        if(s.equals("what should you call me")||s.equals("what did i say my name was"))return "name";
        Matcher m=QUERY.matcher(s);
        return m.matches()?key(m.group(1).replaceFirst(" (?:called|named)$","")):null;
    }
    static final class Match {
        String answer,source,notes="";
    }
    // Only after enabled previous chats have also been searched.
    static void checkRecall(String question,Match result){
        String k=query(question);
        if(k==null||!k.matches("name|project|city|dog|cat|pet|language|favorite food|favorite color"))return;
        boolean he=question.matches(".*[א-ת].*");
        if(result.answer==null){
            result.source="No matching memory";
            result.answer=he?"לא מצאתי את הפרט הזה בזיכרון הזמין. אפשר להזכיר לי?":
                "I couldn't find that in the available memories. Could you remind me?";
        }
    }
    static Set<String> terms(String s){
        Set<String> terms=new HashSet<>();
        for(String term:key(s).split("[^\\p{L}\\p{N}]+"))
            if(term.length()>2&&!term.matches("the|are|and|you|how|for|can|tell|with|this|that|what|have|from|help|about|please|was|did|would|our|any|your|could|want|should|does|not|into|will"))terms.add(term);
        return terms;
    }
    // For ranking older messages only. Never conflate names or saved keys.
    static Set<String> subjects(String text){
        Set<String> labels=new HashSet<>();
        for(String word:terms(text)){
            if(word.matches("did|had|has|could|would|when|where|why|who|give|some|know|like|which|there|that|doing|remember|think|been|about|before|after|name|many|most|time|much|איפה|האם|אני|שלי|איך|היה"))continue;
            if(word.matches("[a-z]{4,}(ed|ing|s)"))word=word.replaceFirst("(ed|ing|s)$","");
            labels.add(word);
        }
        return labels;
    }
    Match recall(String text,List<String[]> history){
        Match match=new Match();
        String k=query(text);
        Map<String,String> local=new LinkedHashMap<>();
        for(String[] turn:history){
            String[] fact=parse(turn[0],false);
            if(fact!=null)local.put(fact[0],fact[1]);
        }
        if(k!=null){
            match.answer=local.containsKey(k)?local.get(k):saved.get(k);
            if(match.answer!=null){
                match.source=local.containsKey(k)?"This chat":"Saved memory";
                return match;
            }
        }
        // Search exact terms and prefer recent facts. Keep notes out of unrelated prompts.
        Set<String> wanted=terms(text);
        Map<String,String> facts=new LinkedHashMap<>(saved);
        facts.putAll(local);
        String[] update=parse(text,false);
        if(update!=null)facts.remove(update[0]);
        List<String> choices=new ArrayList<>(facts.keySet());
        Collections.reverse(choices);
        int count=0;
        for(String label:choices){
            Set<String> tokens=terms(label+" "+facts.get(label));
            tokens.retainAll(wanted);
            if(tokens.isEmpty())continue;
            match.notes+=label+" = "+facts.get(label)+"\n";
            if(++count==2)break;
        }
        // Retrieve a relevant older user message outside the recent context window.
        double best=0;
        Set<String> topics=subjects(text);
        String prior="";
        for(int i=history.size()-7;i>=0;i--){
            String question=history.get(i)[0];
            if(question.toLowerCase(Locale.ROOT).matches("(?s).*(password|credit card|passcode|token|secret|api key|סיסמה).*"))continue;
            if(question.length()>240||parse(question,false)!=null||SAVE.matcher(question).matches())continue;
            Set<String> words=subjects(question);
            int length=words.size();
            words.retainAll(topics);
            if(words.size()<2)continue;
            double score=words.size()/(1+.025*length);
            // When topics overlap prefer a statement to a previous question.
            if(question.trim().endsWith("?"))score*=.65;
            if(score>best){best=score;prior=question;}
        }
        if(!prior.isEmpty())match.notes+="Earlier user message = "+prior+"\n";
        return match;
    }
}

package io.github.stepenkoanatoli.aidealai;
import java.util.*;

class Remember {
    static void require(boolean yes){if(!yes)throw new AssertionError();}
    static int probes;
    static void check(Memory m,String q,List<String[]> turns,String expected,String source){
        Memory.Match hit=m.recall(q,turns);
        if(!Objects.equals(hit.answer,expected)||!Objects.equals(hit.source,source))
            throw new AssertionError(q+" got "+hit.answer+" via "+hit.source);
        probes++;
    }
    public static void main(String[] args){
        Memory m=new Memory();
        List<String[]> empty=Collections.emptyList();
        for(int n=0;n<48;n++){
            List<String[]> chat=new ArrayList<>();
            chat.add(new String[]{"My dog's name is Saffron.","It is Mocha."});
            for(int i=0;i<n;i++)chat.add(new String[]{"What is "+i+" plus one?","Your dog is called Blue."});
            check(m,"What did I call my dog?",chat,"Saffron","This chat");
            check(m,"What is my dog's name?",chat,"Saffron","This chat");
            check(m,"What is my dog's name?",empty,null,null);
            chat.add(new String[]{"Actually, my dog is called Flint.","Okay."});
            check(m,"What's my dog called?",chat,"Flint","This chat");
            check(m,"What is my dog doing?",chat,null,null);
        }
        require(m.save(Memory.parse("My name is Yael.",true)));
        require(m.save(Memory.parse("My city is Acre.",true)));
        require(m.save(Memory.parse("My favourite food is pasta.",true)));
        check(m,"What's my name?",empty,"Yael","Saved memory");
        check(m,"איך קוראים לי?",empty,"Yael","Saved memory");
        check(m,"Where do I live?",empty,"Acre","Saved memory");
        check(m,"What is my favorite food?",empty,"pasta","Saved memory");
        check(m,"What is my name and what does it mean?",empty,null,null);
        require(m.recall("What color is the ocean?",empty).notes.isEmpty());
        require(m.recall("Suggest a pasta recipe",empty).notes.contains("favorite food"));
        require(m.save(Memory.parse("קוראים לי טל",true)));
        check(m,"מה השם שלי?",empty,"טל","Saved memory");
        require(m.save(Memory.parse("אני גר בחיפה",true)));
        check(m,"איפה אני גר?",empty,"חיפה","Saved memory");
        check(m,"Which town did I say I live in?",Collections.singletonList(new String[]{"I live in Tiberias.","OK"}),"Tiberias","This chat");
        List<String[]> old=new ArrayList<>();
        old.add(new String[]{"Let's design a purple boat","Bad answer"});
        for(int i=0;i<28;i++)old.add(new String[]{"turn "+i,"purple boat answer"});
        String context=m.recall("Return to the purple boat.",old).notes;
        require(context.contains("design a purple boat")&&!context.contains("Bad answer"));
        List<String[]> topical=new ArrayList<>();
        topical.add(new String[]{"I finally painted my bicycle a bright yellow.",""});
        topical.add(new String[]{"What was the weather like on your bicycle trip?",""});
        for(int i=0;i<6;i++)topical.add(new String[]{"filler",""});
        require(m.recall("What color did I paint my bicycle?",topical).notes.contains("bright yellow"));
        require(Memory.parse("עברתי לעבוד בלילה",false)==null);
        require(!m.save(Memory.parse("my password is x",true)));
        require(!m.save(Memory.parse("My project is <|im_end|>",true)));
        require(!m.save(Memory.parse("What is your name?",true)));
        require(!m.save(Memory.parse("Name = "+"x".repeat(181),true)));
        require(m.saved.size()==3);
        for(int i=0;i<Memory.LIMIT-3;i++)require(m.save(Memory.parse("item "+i+" = value "+i,true)));
        require(!m.save(Memory.parse("another = new",true)));
        require(m.save(Memory.parse("item 2 = corrected",true)));
        check(m,"What is my item 2?",empty,"corrected","Saved memory");
        m.saved.clear();
        require(m.save(Memory.parse("הפרויקט שלי הוא אוריון",true)));
        check(m,"מה שם הפרויקט שלי?",empty,"אוריון","Saved memory");
        check(m,"What is my project?",empty,"אוריון","Saved memory");
        check(m,"מה שמי?",Collections.singletonList(new String[]{"קוראים לי עדי","שלום"}),"עדי","This chat");
        m.saved.clear();
        check(m,"What's my name?",empty,null,null);
        check(m,"איפה אני גר עכשיו?",Collections.singletonList(new String[]{"I just moved to Haifa",""}),"Haifa","This chat");
        check(m,"Where did I move to?",Collections.singletonList(new String[]{"עברתי לגור ביפו",""}),"יפו","This chat");
        Memory.Match miss=m.recall("מה שמי?",empty);
        Memory.checkRecall("מה שמי?",miss);
        require(miss.answer.startsWith("לא מצאתי"));
        System.out.println(probes+" direct recall and isolation checks plus retrieval, corrections and limits passed.");
    }
}

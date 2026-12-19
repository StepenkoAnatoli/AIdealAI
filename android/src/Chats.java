package io.github.stepenkoanatoli.aidealai;

import android.content.SharedPreferences;
import org.json.JSONArray;
import org.json.JSONException;
import java.util.ArrayList;
import java.util.List;

/** A bounded private conversation list. Persistence is an explicit user choice. */
final class Chats {
    static final class Turn {
        final String question,answer,model;
        final boolean complete;
        Turn(String question,String answer,String model,boolean complete){
            this.question=question;this.answer=answer;this.model=model;this.complete=complete;
        }
    }
    static final class Thread {
        final ArrayList<Turn> turns=new ArrayList<>();
        String world="",draft="",summary="";
        String title(){return turns.isEmpty()?"New chat":turns.get(0).question.replace('\n',' ').trim();}
        List<String[]> context(){
            ArrayList<String[]> list=new ArrayList<>();
            for(Turn t:turns)if(t.complete)list.add(new String[]{t.question,t.answer});
            return list;
        }
    }
    static final int THREADS=16,TURNS=48;
    final Memory memory=new Memory();
    boolean recallHistory;
    // Search retained user statements only. Deletion immediately removes their influence.
    Memory.Match recall(String question,List<String[]> context){
        Memory.Match hit=memory.recall(question,context);
        String reviewed=memory.saved.get(Memory.query(question));
        if(reviewed!=null&&hit.answer!=null&&!reviewed.equalsIgnoreCase(hit.answer)){
            hit.source="Memory conflict";
            hit.answer=question.matches(".*[א-ת].*")?"בשיחה כתוב "+hit.answer+", ובזיכרון נשמר "+reviewed+". מה נכון עכשיו?":
                "This chat says "+hit.answer+" and your saved note says "+reviewed+". Which is current?";
            return hit;
        }
        if(hit.answer!=null||!saved||!recallHistory||Memory.query(question)==null)return hit;
        String value=null;
        for(Thread t:list){
            if(t==current||!t.world.isEmpty())continue;
            Memory.Match match=new Memory().recall(question,t.context());
            if(match.answer==null)continue;
            if(value!=null&&!value.equalsIgnoreCase(match.answer)){
                hit.source="Conflicting chats";
                hit.answer=question.matches(".*[א-ת].*")?"מצאתי תשובות שונות בשיחות קודמות. מה נכון עכשיו?":
                    "I found different answers in older chats. Which value is current?";
                return hit;
            }
            value=match.answer;
        }
        if(value!=null){hit.source="Earlier chat";hit.answer=value;}
        return hit;
    }
    void storeNotes(){
        JSONArray notes=new JSONArray();
        for(java.util.Map.Entry<String,String> item:memory.saved.entrySet())
            notes.put(new JSONArray().put(item.getKey()).put(item.getValue()));
        if(notes.length()==0)prefs.edit().remove("personalNotes").apply();
        else prefs.edit().putString("personalNotes",notes.toString()).apply();
    }
    final ArrayList<Thread> list=new ArrayList<>();
    Thread current=new Thread();
    private final SharedPreferences prefs;
    boolean saved;
    Chats(SharedPreferences prefs){
        this.prefs=prefs;saved=prefs.getBoolean("saveChats",false);
        recallHistory=saved&&prefs.getBoolean("recallHistory",false);
        try{
            JSONArray notes=new JSONArray(prefs.getString("personalNotes","[]"));
            for(int i=0;i<notes.length()&&i<Memory.LIMIT;i++){
                JSONArray pair=notes.getJSONArray(i);
                memory.save(new String[]{pair.getString(0),pair.getString(1)});
            }
        }catch(JSONException unreadable){memory.saved.clear();}
        if(!saved)return;
        try {
            JSONArray data=new JSONArray(prefs.getString("threads","[]"));
            for(int i=0;i<data.length()&&i<THREADS;i++){
                JSONArray rows=data.getJSONArray(i);Thread thread=new Thread();
                thread.world=rows.getString(0);
                for(int j=1;j<rows.length()&&j<=TURNS;j++){
                    JSONArray message=rows.getJSONArray(j);
                    thread.turns.add(new Turn(message.getString(0),message.getString(1),message.getString(2),message.getBoolean(3)));
                }
                if(!thread.turns.isEmpty())list.add(thread);
            }
        } catch(JSONException unreadable){list.clear();}
    }
    void fresh(){current=new Thread();}
    void forget(Thread t){list.remove(t);if(t==current)fresh();store();}
    void add(Turn turn){
        current.turns.add(turn);
        if(current.turns.size()>TURNS)current.turns.remove(0);
        list.remove(current);list.add(0,current);
        if(list.size()>THREADS)list.remove(list.size()-1);
        store();
    }
    void store(){
        SharedPreferences.Editor edit=prefs.edit().putBoolean("saveChats",saved);
        if(!saved){recallHistory=false;edit.remove("recallHistory").remove("threads").apply();return;}
        edit.putBoolean("recallHistory",recallHistory);
        JSONArray data=new JSONArray();
        for(Thread thread:list) {
            JSONArray rows=new JSONArray().put(thread.world);
            for(Turn t:thread.turns)rows.put(new JSONArray().put(t.question).put(t.answer).put(t.model).put(t.complete));
            data.put(rows);
        }
        edit.putString("threads",data.toString()).apply();
    }
}

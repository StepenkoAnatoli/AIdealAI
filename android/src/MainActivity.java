package io.github.stepenkoanatoli.aidealai;

import android.app.ActivityManager;
import android.app.AlertDialog;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.res.ColorStateList;
import android.graphics.Insets;
import android.graphics.Typeface;
import android.os.Build;
import android.os.Bundle;
import android.text.*;
import android.text.style.StyleSpan;
import android.view.*;
import android.view.inputmethod.InputMethodManager;
import android.widget.*;
import android.window.OnBackInvokedDispatcher;
import java.io.File;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.*;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class MainActivity extends Studio {
    private static final int CHAT=0,WORLD=1,IDEALS=2,MODELS=3,HISTORY=4,DETAILS=5,PICK=6,SETTINGS=7,LOG=8,GUIDE=9,PLAN=10,NOTES=11,LIBRARY=12;
    private String noteDraft="";
    private static final String[] TABS={"Chat","World","Ideals","Models"};
    private static final String[] ICONS={"chat","earth","ideals","layers"};
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private SharedPreferences prefs;
    private Chats chats;
    private File dir;
    private int selected,suggested,page,metric;
    private long ram;
    private String values,editing,goal="Reduce violence and poverty without neglecting those born with less.";
    private long seed=42;
    private int trade=65,care=50;
    private Civilization society=new Civilization(seed,Generations.SETTING);
    private Outlook projection;
    private int focus, interpreted;
    private boolean adapted, close, wordsOnly;
    private static final String[] BURDEN={"People in poverty","Harm incidents","Still poor among the 100 lowest starters",
        "People going hungry","People out of work","Sick residents","Skill gap to 100%","Mean of seven burdens"};
    private static final class Year {
        int policy;
        String actor,report;
        int poor,harm,lowest,hungry,sick,unemployed,behind,missed,chronic;
        int population,cohort,births,deaths,moved,children,poorChildren;
        Generations.Path[] comparison;
        int[] forecast;
        Year(int p,String a,int[] f,String r){policy=p;actor=a;forecast=f;report=r;}
    }
    private final ArrayList<Year> years=new ArrayList<>();
    private LinearLayout root,body,notice,nav;
    private ScrollView scroll;
    private EditText input;
    private TextView status,priority;
    private ProgressBar progress;
    private Art.Icon stop;
    private boolean busy;
    private volatile boolean cancelled,gone;
    private LocalAI ai;
    private int loaded=-1;
    private final static Pattern EMPHASIS=Pattern.compile("\\*\\*([^*\\n]+)\\*\\*");

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        prefs=getSharedPreferences("settings",MODE_PRIVATE);
        dir=getFilesDir(); chats=new Chats(prefs);
        ActivityManager.MemoryInfo info=new ActivityManager.MemoryInfo();
        getSystemService(ActivityManager.class).getMemoryInfo(info);
        ram=info.totalMem;
        suggested=0;
        selected=prefs.getInt("model",suggested);
        if(selected<0||selected>=Weights.ALL.length)selected=suggested;
        values=prefs.getString("ideals",LocalAI.IDEALS); editing=values;
        boolean systemDark=(getResources().getConfiguration().uiMode&48)==32;
        palette(prefs.getBoolean("night",systemDark));
        setTheme(dialogThemeForControls());
        if(Build.VERSION.SDK_INT>=33)getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
            OnBackInvokedDispatcher.PRIORITY_DEFAULT,this::back);
        show(CHAT);
    }
    private int dialogThemeForControls(){
        return night?android.R.style.Theme_Material_NoActionBar:android.R.style.Theme_Material_Light_NoActionBar;
    }
    private void back(){
        if(busy){say("Use Stop to cancel the current task.");return;}
        if(page==LIBRARY){libraryBack();return;}
        if(page==NOTES){show(HISTORY);return;}
        if(page==GUIDE){show(MODELS);return;}
        if(page==PLAN||page==PICK||page==DETAILS||page==SETTINGS||page==LOG){show(WORLD);return;}
        if(page!=CHAT){show(CHAT);return;}
        if(!chats.current.turns.isEmpty()){newChat();return;}
        finish();
    }
    @Override public void onBackPressed(){back();}
    private void say(String s){Toast.makeText(this,s,Toast.LENGTH_SHORT).show();}
    private void hideKeys(){getSystemService(InputMethodManager.class).hideSoftInputFromWindow(getWindow().getDecorView().getWindowToken(),0);}
    @Override void click(View v,Runnable action) {
        super.click(v,()->{if(busy) say("Wait for this task or tap Stop.");else action.run();});
    }
    private void remember(){
        if(input==null)return;
        String s=input.getText().toString();
        if(page==CHAT)chats.current.draft=s;
        if(page==WORLD)goal=s;
        if(page==NOTES)noteDraft=s;
        if(page==LIBRARY)search=s.trim();
        if(page==IDEALS)editing=s;
        input=null;
    }
    private boolean tuned(){return selected==0&&prefs.getBoolean("adaptChat",true);}
    private Weights model(){return Weights.ALL[selected];}
    private boolean ready(){return model().ready(dir);}
    private void show(int destination){
        if(gone)return;
        remember();page=destination;
        root=stack(false); root.setBackgroundColor(bg);root.setFocusableInTouchMode(true);
        if(Build.VERSION.SDK_INT>=35)fitSystemBars(root);
        header();
        scroll=new ScrollView(this);
        scroll.setVerticalScrollBarEnabled(false);
        body=stack(false);body.setPadding(dp(pad),dp(5),dp(pad),dp(20));
        scroll.addView(body,new ScrollView.LayoutParams(FULL,WRAP));
        root.addView(scroll,new LinearLayout.LayoutParams(FULL,0,1));
        switch(page){
            case CHAT: if(ready())chat(false);
                else if(!chats.current.turns.isEmpty()){
                    chat(true);
                    action(body,"layers","Get a model to reply",true,10,()->show(MODELS));
                }else welcome();break;
            case HISTORY: history();break;
            case NOTES: memories();break;
            case LIBRARY: libraryPage();break;
            case SETTINGS: scenarios();break;
            case LOG: timeline();break;
            case GUIDE: guide();break;
            case DETAILS: details(years.get(years.size()-1));break;
            case PICK: policies();break;
            case PLAN: planner();break;
            case WORLD: world();break;
            case IDEALS: principles();break;
            case MODELS: models();break;
            default:throw new IllegalStateException();
        }
        taskBar();
        if(page==CHAT&&ready()) composer();
        navigation();
        setContentView(root);
        if(page==CHAT&&!chats.current.turns.isEmpty())bottom();
        // Preserve space for the keyboard and composer in short viewports.
        final LinearLayout container=root,menu=nav;
        root.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            int available=b-t-container.getPaddingTop()-container.getPaddingBottom();
            if(available>0)menu.setVisibility(available<dp(315)&&input!=null&&input.hasFocus()?View.GONE:View.VISIBLE);
        });
    }
    private void header(){
        boolean subpage=page==PLAN||page==PICK||page==DETAILS||page==LOG||page==SETTINGS;
        LinearLayout h=row(root,0);h.setPadding(dp(page==HISTORY||subpage?4:pad),dp(5),dp(7),dp(3));
        if(page==LIBRARY)tool(h,"back",reading==null?"Back to chat":"Back to library",this::libraryBack);
        else if(page==NOTES)tool(h,"back","Back to history",()->show(HISTORY));
        else if(page==GUIDE) tool(h,"back","Back to models",()->show(MODELS));
        else if(subpage) tool(h,"back","Back to world",()->show(WORLD));
        else if(page==HISTORY) tool(h,"back","Back to chat",()->show(CHAT));
        else{logo(h,34);gap(h,10);}
        LinearLayout brand=put(h,stack(false),0,WRAP,0);
        TextView name=text(brand,page==HISTORY?"Conversations":page==NOTES?"Memory":subpage?"World":"AIdealAI",20,ink,true,0);
        name.setLetterSpacing(-.035f); name.setTypeface(Typeface.DEFAULT_BOLD);ellipsis(name);
        if(page==CHAT&&ready()){
            TextView choice=text(brand,model().label+(compactPhone()?"":"  ·  Local"),12,accent,true,1);
            ellipsis(choice);click(brand,()->show(MODELS));brand.setContentDescription("Switch model, "+model().label);
            tool(h,"new","New chat",this::newChat);
        }
        if(page==WORLD&&society.year()>0&&fontScale()<1.4f) {
            LinearLayout next=put(h,stack(true),WRAP,48,0);
            put(next,type("Next year",14,accent,true),WRAP,WRAP,0);
            icon(next,"down",accent,0,22,17);click(next,()->scroll.smoothScrollTo(0,priority.getTop()-dp(6)));
        }
        if(page==CHAT)tool(h,"book","Open library",()->openLibrary(""));
        if(page==CHAT)tool(h,"history","Chat history",()->{hideKeys();show(HISTORY);});
        if(page==HISTORY)tool(h,"new","New chat",this::newChat);
        tool(h,night?"sun":"moon",night?"Light theme":"Dark theme",()->{
            int y=scroll.getScrollY();palette(!night);setTheme(dialogThemeForControls());
            prefs.edit().putBoolean("night",night).apply();show(page);
            scroll.post(()->scroll.scrollTo(0,y));
        });
    }
    private void navigation(){
        line(root,0);
        nav=row(root,0);nav.setBackgroundColor(surface);inset(nav,5,6);
        for(int i=0;i<4;i++){
            int dest=i;
            boolean active=page==i||(i==CHAT&&(page==HISTORY||page==NOTES||page==LIBRARY))||(i==WORLD&&(page==DETAILS||page==PLAN||page==PICK||page==SETTINGS||page==LOG))||(i==MODELS&&page==GUIDE);
            LinearLayout item=put(nav,stack(false),0,WRAP,0);
            item.setGravity(Gravity.CENTER_HORIZONTAL);item.setMinimumHeight(dp(54));
            LinearLayout tile=put(item,stack(true),54,30,0);tile.setGravity(Gravity.CENTER);
            if(active)tile.setBackground(box(tint,16,0));
            icon(tile,ICONS[i],active?accent:muted,0,24,21);
            TextView name=text(item,TABS[i],12,active?accent:muted,true,3);name.setGravity(Gravity.CENTER);
            item.setSelected(active);item.setContentDescription(TABS[i]);
            click(item,()->{hideKeys();if(page==dest)scroll.smoothScrollTo(0,0);else show(dest);});
        }
    }
    private void welcome(){
        link(body,"book","Knowledge library",()->openLibrary(""));
        evidenceLink();
        landscape(body,"What would\nyou change?",null,false);
        LinearLayout start=card(body,12,14);
        LinearLayout labelRow=row(start,0);
        icon(labelRow,"earth",accent,tint,36,21);gap(labelRow,11);
        text(labelRow,"Run a society",20,ink,true,0);
        sub(start,"300 people. Three countries. How would you divide one year’s budget?",8);
        action(start,"arrow","Explore without a model",true,12,()->show(WORLD));
        text(body,"Start with a local AI",23,ink,true,compactPhone()?13:23);
        sub(body,"Qwen3 0.6B includes the English and Hebrew chat adapter and World goals. Chat runs on this phone.",7);
        LinearLayout choice=row(body,17);
        choice.setBackground(box(surface,18,stroke));inset(choice,14,13);
        icon(choice,"layers",accent,tint,42,23);gap(choice,12);
        LinearLayout label=put(choice,stack(false),0,WRAP,0);
        text(label,model().label,17,ink,true,0);
        text(label,selected==suggested?"Suggested for this phone":"Tap to change model",13,muted,false,3);
        icon(choice,"down",muted,0,20,18);click(choice,()->show(MODELS));
        action(body,"download",downloadLabel(model()),true,12,()->askInstall(selected));
        LinearLayout info=row(body,12);info.setGravity(Gravity.CENTER);
        icon(info,"shield",muted,0,17,16);gap(info,5);
        put(info,type("Chat stays on this device",13,muted,false),WRAP,WRAP,0);
        link(body,"balance","Compare models",()->show(GUIDE));
    }
    private Knowledge library;
    private Evidence evidence;
    private String lookup(String question){
        if(!Evidence.recognizes(question))return null;
        try{
            if(evidence==null)evidence=new Evidence(getAssets().open("indicators.tsv"));
            return evidence.answer(question);
        }catch(java.io.IOException e){return "The offline evidence file could not be opened.";}
    }
    private String search="";
    private Knowledge.Section reading;
    private int browse;
    private void openLibrary(String q){
        hideKeys();search=q;reading=null;browse=0;
        if(library!=null){show(LIBRARY);return;}
        task("Opening the offline library…",()->{
            Knowledge data=new Knowledge(getAssets().open("lessons.bin"));
            return ()->{library=data;show(LIBRARY);};
        },this::say);
    }
    private void libraryBack(){
        hideKeys();
        if(reading!=null){reading=null;show(LIBRARY);}
        else show(CHAT);
    }
    private void readSection(Knowledge.Section s){reading=s;show(LIBRARY);}
    private void evidenceLink(){
        link(body,"book","Evidence lab  ·  נתונים",()->startActivity(new Intent(this,DashboardActivity.class).putExtra("atlas",true)));
    }
    private void libraryPage(){
        if(reading!=null){
            Knowledge.Section s=reading;
            caption(body,s.subject.toUpperCase(Locale.ROOT),6);title(body,s.lesson);
            text(body,s.title,20,accent,true,12);
            for(String block:s.body.split("\n\n")){
                TextView t=text(body,"",16,ink,false,12);
                t.setText(formatted(block));t.setLineSpacing(dp(5),1);t.setTextIsSelectable(true);
            }
            caption(body,"LESSON REFERENCES",22);sub(body,s.sources,6);
            sub(body,"References apply to the lesson as a whole. Check the original sources before relying on an example.",6);
            List<Knowledge.Section> sections=library.lessons.get(s.id);
            int i=sections.indexOf(s);
            if(i+1<sections.size())action(body,"arrow","Next section",true,14,()->readSection(sections.get(i+1)));
            if(i>0)link(body,"back","Previous section",()->readSection(sections.get(i-1)));
            caption(body,"RELATED LESSONS",18);
            for(String id:library.related.get(s.id)){
                Knowledge.Section first=library.lessons.get(id).get(0);
                link(body,"book",first.lesson,()->readSection(first));
            }
            link(body,"book","Return to library",this::libraryBack);
            return;
        }
        title(body,"Knowledge library");
        evidenceLink();
        sub(body,library.lessons.size()+" lessons   ·   "+library.sections.size()+" sections   ·   Offline",6);
        LinearLayout box=card(body,16,13);
        input=field(search,"Search lessons or calculate",3,1800);put(box,input,FULL,WRAP,0);
        action(box,"book","Search",true,6,()->{hideKeys();browse=0;show(LIBRARY);});
        sub(box,"Try poverty in Israel, עוני בישראל or 15% of 240. For other economies, use English names or three-letter codes.",9);
        List<Knowledge.Section> list;
        if(search.isEmpty()){
            list=new ArrayList<>();
            for(List<Knowledge.Section> group:library.lessons.values())list.add(group.get(0));
            caption(body,"LESSONS   "+(browse+1)+"–"+Math.min(browse+16,list.size()),22);
            list=list.subList(browse,Math.min(list.size(),browse+16));
        }else{
            link(body,"back","All lessons",()->{input.setText("");browse=0;show(LIBRARY);});
            String indicator=lookup(search);
            if(indicator!=null){
                LinearLayout result=card(body,9,14);
                caption(result,"EVIDENCE LAB",0);text(result,indicator,17,ink,true,9);
                return;
            }
            String phrase=Conversation.translate(search);
            if(phrase!=null){
                LinearLayout phrasebook=card(body,9,14);
                caption(phrasebook,"PHRASEBOOK",0);text(phrasebook,phrase,20,ink,true,9);
                return;
            }
            String calculation=Reasoning.answer(search);
            if(calculation!=null){
                LinearLayout checked=card(body,9,14);
                caption(checked,"CHECKED STEPS",0);text(checked,calculation,18,ink,true,9);
                return;
            }
            list=library.search(search);
            if(list.isEmpty()){sub(body,"No match. Try a subject or a shorter phrase.",10);return;}
            caption(body,"MATCHING SECTIONS",9);
            sub(body,"Numbers in a lesson example may differ from your question.",6);
        }
        String subject="";
        for(Knowledge.Section s:list){
            if(search.isEmpty()&&!s.subject.equals(subject)){
                subject=s.subject;caption(body,subject.toUpperCase(Locale.ROOT),19);
            }
            LinearLayout item=card(body,9,13);
            if(search.isEmpty()){
                text(item,s.lesson,16,ink,true,0);
                sub(item,library.lessons.get(s.id).size()+" sections",4);
            }else{
                text(item,s.lesson,13,accent,true,0);text(item,s.title,17,ink,true,4);
                TextView extract=text(item,"",14,muted,false,6);
                extract.setText(formatted(s.body.substring(0,Math.min(s.body.length(),240))));
                extract.setMaxLines(3);extract.setEllipsize(TextUtils.TruncateAt.END);
            }
            click(item,()->{hideKeys();readSection(s);});
        }
        if(search.isEmpty()){
            if(browse+16<library.lessons.size())link(body,"arrow","More lessons",()->{browse+=16;show(LIBRARY);});
            if(browse>0)link(body,"back","Previous lessons",()->{browse-=16;show(LIBRARY);});
        }
    }
    private void starter(String glyph,int fg,int fill,String prompt){
        LinearLayout r=row(body,9);r.setBackground(box(surface,17,stroke));inset(r,12,compactPhone()?8:12);
        icon(r,glyph,fg,fill,36,19);gap(r,11);
        text(r,prompt,15,ink,true,0);gap(r,7);icon(r,"right",muted,0,16,16);
        click(r,()->{
            if(input.length()>0){say("Send or clear the draft first.");return;}
            input.setText(prompt);send();
        });
    }
    private void chat(boolean pending){
        if(chats.current.turns.isEmpty()&&!pending){
            if(!chats.current.world.isEmpty()){
                caption(body,"WORLD DISCUSSION",8);
                text(body,chats.current.world.split("\n")[0],20,ink,true,6);
                LinearLayout panel=card(body,14,15);
                text(panel,chats.current.summary,16,ink,false,0);
                sub(body,"This snapshot is attached to the conversation. Edit the question below or send it.",14);
                return;
            }
            landscape(body,"What’s on\nyour mind?",null,false);
            caption(body,"START A CONVERSATION",compactPhone()?13:23);
            starter("balance",amber,warm,"Do people born poor have less freedom?");
            starter("earth",accent,tint,"How could countries work together to prevent violence?");
            starter("star",blue,sky,"What could go wrong if AI governed the world?");
            link(body,"history","Saved memories",()->show(NOTES));
            return;
        }
        if(!chats.current.world.isEmpty()){
            text(body,"World discussion  ·  "+chats.current.world.split("\n")[0],13,accent,true,5);
            link(body,"book","Check simulation record",()->alert("Simulation record",chats.current.world));
        }
        for(int i=0;i<chats.current.turns.size();i++){
            Chats.Turn turn=chats.current.turns.get(i);
            user(turn.question);
            response(turn.model).setText(formatted(turn.answer));
            answerTools(turn,!pending&&i==chats.current.turns.size()-1);
        }
    }
    private void user(String question){
        LinearLayout r=row(body,13);r.setGravity(Gravity.END);r.setPadding(dp(25),0,0,0);
        TextView t=put(r,type(question,16,ink,false),WRAP,WRAP,0);
        t.setBackground(box(tint,19,0));inset(t,15,11);t.setTextIsSelectable(true);
    }
    private TextView response(String engine){
        LinearLayout r=row(body,20);logo(r,25);gap(r,8);
        text(r,"AIdealAI",15,ink,true,0);
        put(r,type(engine,12,muted,false),WRAP,WRAP,0);
        TextView t=text(body,"",16,ink,false,10);t.setLineSpacing(dp(6),1);t.setTextIsSelectable(true);return t;
    }
    private CharSequence formatted(String raw){
        SpannableStringBuilder out=new SpannableStringBuilder();
        Matcher m=EMPHASIS.matcher(raw);int end=0;
        while(m.find()){
            out.append(raw,end,m.start());int start=out.length();
            out.append(m.group(1));out.setSpan(new StyleSpan(Typeface.BOLD),start,out.length(),Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
            end=m.end();
        }
        return out.append(raw,end,raw.length());
    }
    private void answerTools(Chats.Turn turn,boolean latest){
        LinearLayout r=row(body,0);
        tool(r,"copy","Copy reply",()->{
            getSystemService(ClipboardManager.class).setPrimaryClip(ClipData.newPlainText("AIdealAI",turn.answer));
            if(Build.VERSION.SDK_INT<33)say("Copied");
        });
        tool(r,"book","Find lesson",()->openLibrary(turn.question));
        if(latest)tool(r,"again","Regenerate reply",()->{
            if(!input.getText().toString().trim().isEmpty()){say("Send or clear the draft first.");return;}
            input.setText(turn.question);send(true);
        });
    }
    private void composer(){
        LinearLayout outer=row(root,0);inset(outer,pad-3,9);
        LinearLayout wrap=row(outer,0);wrap.setBackground(box(surface,25,stroke));
        wrap.setPadding(dp(16),dp(4),dp(5),dp(4));
        input=field(chats.current.draft,"Ask anything…",4,1800);
        put(wrap,input,0,WRAP,0);gap(wrap,6);
        Art.Icon send=icon(wrap,"send",onAccent,accent,48,23);
        send.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_YES);send.setContentDescription("Send");
        click(send,this::send);
    }
    private void bottom(){
        ScrollView s=scroll;LinearLayout content=body;
        s.post(()->s.scrollTo(0,content.getHeight()));
    }
    private void send(){send(false);}
    private void send(boolean retry){
        String q=input.getText().toString().trim();if(q.isEmpty())return;
        if(!retry&&(q.startsWith("/find ")||q.startsWith("חפש בספרייה "))){
            openLibrary(q.substring(q.startsWith("/")?6:"חפש בספרייה ".length()).trim());return;
        }
        Matcher saveRequest=Memory.SAVE.matcher(q);
        if(!retry&&saveRequest.matches()&&!q.endsWith("?")){
            reviewNote(q);return;
        }
        hideKeys();input.setText("");chats.current.draft="";
        Chats.Thread thread=chats.current;
        Chats.Turn replaced=retry?thread.turns.remove(thread.turns.size()-1):null;
        List<String[]> history=thread.context();
        String indicator=thread.world.isEmpty()?lookup(q):null;
        String fact=indicator!=null?indicator:Civilization.recordedAnswer(thread.world,q);
        Memory.Match recall=chats.recall(q,history);
        Memory.checkRecall(q,recall);
        String calculated=fact==null&&recall.answer==null?Reasoning.answer(q):null;
        String translated=Conversation.translate(q);
        String local=Conversation.local(q,history);
        String label=indicator!=null?"Evidence lab":calculated!=null?"Checked steps":fact!=null?"World record":recall.answer!=null?recall.source:translated!=null?"Phrasebook":local!=null?"Chat helper":model().label+(tuned()?(prefs.getBoolean("trial8",false)?" · Trial":" · Tuned"):"");
        if(calculated!=null){fact=calculated;}
        if(fact==null)fact=recall.answer;
        if(fact==null)fact=translated!=null?translated:local;
        body.removeAllViews();if(!thread.turns.isEmpty()||!thread.world.isEmpty())chat(true);
        user(q);TextView output=response(label);output.setText("…");bottom();
        if(fact!=null){
            complete(q,fact,label,output,true);
            return;
        }
        task("Reading your question…",()->{
            LocalAI engine=engine();
            engine.world=thread.world;engine.memories=recall.notes;engine.restore(history);
            update("Writing on your phone…");
            String reply=engine.answer(q,partial->ui(()->{
                boolean follow=!scroll.canScrollVertically(1)||body.getHeight()-scroll.getHeight()-scroll.getScrollY()<dp(60);
                output.setText(partial);if(follow)bottom();
            }),this::stopped,(int)System.nanoTime());
            if(q.matches(".*[א-ת].*")&&!q.contains("חזור")&&Conversation.clean(reply).equals(Conversation.clean(q)))
                reply="לא הבנתי מספיק כדי לענות. אפשר לנסח את השאלה אחרת או לתת דוגמה?";
            String answer=reply+(engine.clipped?"\n\n[Reply limit reached]":"");
            return ()->complete(q,answer,label,output,true);
        },err->{
            if(replaced!=null){
                thread.turns.add(replaced);show(CHAT);say(err);return;
            }
            String partial=output.getText().toString();
            complete(q,(partial.equals("…")?"":partial+"\n")+err,label,output,false);
        });
    }
    private void complete(String question,String answer,String model,TextView output,boolean success){
        boolean follow=!scroll.canScrollVertically(1);
        Chats.Turn turn=new Chats.Turn(question,answer,model,success);chats.add(turn);
        if(chats.current.turns.size()==Chats.TURNS){
            body.removeAllViews();chat(false);
        }else{
            output.setText(formatted(answer));answerTools(turn,true);
        }
        if(follow)bottom();
    }
    private void newChat(){hideKeys();remember();chats.fresh();show(CHAT);}
    private void memories(){
        title(body,"Saved memories");
        sub(body,"Save up to 128 short facts across conversations. Only facts you approve stay on this phone, independently of chat history. Avoid secrets.",7);
        LinearLayout entry=card(body,14,15);
        text(entry,"Add or update a fact",16,ink,true,0);
        input=field(noteDraft,"My name is Maya",3,225);
        put(entry,input,FULL,WRAP,5);
        action(entry,"star","Review memory",true,8,()->reviewNote(input.getText().toString()));
        sub(entry,"Use “My project is Orion” or “Project = Orion”. You can also type “Remember my project is Orion” in chat.",10);
        if(!chats.memory.saved.isEmpty()){
            caption(body,"ON THIS PHONE",19);
            ArrayList<String> keys=new ArrayList<>(chats.memory.saved.keySet());
            java.util.Collections.reverse(keys);
            for(String k:keys){
                LinearLayout panel=card(body,10,14);
                LinearLayout h=row(panel,0);
                text(h,k,16,accent,true,0);
                tool(h,"delete","Forget "+k,()->confirm("Forget "+k+"?","This removes the saved fact. Earlier messages remain in their chats.","Forget",()->{
                    chats.memory.saved.remove(k);chats.storeNotes();input.setText("");show(NOTES);
                }));
                text(panel,chats.memory.saved.get(k),16,ink,false,6);
                link(panel,"again","Edit "+k,()->{
                    input.setText(k+" = "+chats.memory.saved.get(k));input.setSelection(input.length());
                    scroll.smoothScrollTo(0,0);input.requestFocus();
                });
            }
            action(body,"delete","Forget all memories",false,15,()->confirm("Forget all saved facts?",
                "Earlier messages remain in their chats. Delete those conversations separately.","Forget all",()->{
                    chats.memory.saved.clear();chats.storeNotes();input.setText("");show(NOTES);
                }));
        }
        link(body,"back","Back to conversations",()->show(HISTORY));
    }
    private void reviewNote(String raw){
        Matcher cmd=Memory.SAVE.matcher(raw.trim());
        String[] pair=Memory.parse(cmd.matches()?cmd.group(1):raw,true);
        if(pair==null){say("Use a short fact such as My name is Maya. Avoid sensitive information.");return;}
        String old=chats.memory.saved.get(pair[0]);
        confirm(old==null?"Save for future chats?":"Replace saved memory?",
            (old==null?"":"Previously saved • "+old+"\n\n")+pair[0]+" = "+pair[1]+
            "\n\nSaved separately from chat history on this phone. Manage it under Chat history → Saved memories.",
            "Save",()->{
                if(!chats.memory.save(pair)){say("Memory is full. Remove an older fact first.");return;}
                chats.storeNotes();input.setText("");hideKeys();
                if(page==CHAT)chats.current.draft="";
                show(page);say("Memory saved");
            });
    }
    private void history(){
        link(body,"star","Saved memories",()->show(NOTES));
        LinearLayout save=card(body,6,15),control=row(save,0);
        text(control,"Save on this phone",16,ink,true,0);
        Switch keep=put(control,new Switch(this),WRAP,48,0);keep.setChecked(chats.saved);
        keep.setContentDescription("Save on this phone");
        sub(save,chats.saved?"Up to 16 chats stay on this phone, with the last 48 exchanges in each. Saved memories are separate.":"Chats last for this session only. Enable saving to keep them when the app closes.",2);
        click(control,keep::performClick);
        keep.setOnClickListener(v->{
            if(chats.saved){
                keep.setChecked(true);
                confirm("Remove saved history?","Chats will stay in this session only. Saved memories are separate.","Remove",()->{chats.saved=false;chats.store();show(HISTORY);});
            }else{chats.saved=true;chats.store();show(HISTORY);}
        });
        if(chats.saved){
            LinearLayout recall=row(save,9);
            text(recall,"Recall across saved chats",16,ink,true,0);
            Switch enable=put(recall,new Switch(this),WRAP,48,0);
            enable.setChecked(chats.recallHistory);enable.setContentDescription("Recall across saved chats");
            enable.setOnClickListener(v->{chats.recallHistory=enable.isChecked();chats.store();});
            sub(save,"Look for answers to direct questions about you in your older messages. Forgetting a note leaves old conversations intact.",5);
        }
        action(body,"new","New chat",true,16,this::newChat);
        if(chats.list.isEmpty()){sub(body,"Your conversations will appear here.",24);return;}
        caption(body,"RECENT CHATS",24);
        for(Chats.Thread t:chats.list){
            LinearLayout r=row(body,6);icon(r,"chat",accent,tint,36,18);gap(r,10);
            LinearLayout details=put(r,stack(false),0,WRAP,0);inset(details,0,8);
            TextView question=text(details,t.title(),16,ink,true,0);
            question.setMaxLines(2);question.setEllipsize(TextUtils.TruncateAt.END);
            text(details,t.turns.get(t.turns.size()-1).model+"  ·  "+t.turns.size()+(t.turns.size()==1?" reply":" replies"),13,muted,false,4);
            click(details,()->{chats.current=t;show(CHAT);});
            tool(r,"delete","Delete chat",()->confirm("Delete this chat?",t.title(),"Delete",()->{chats.forget(t);show(HISTORY);}));
            line(body,4);
        }
    }
    private void world(){
        int year=society.year();
        Year last=year==0?null:years.get(year-1);
        landscape(body,"Year "+year,Civilization.SETTINGS[society.setting]+"  ·  "+society.current().people()+" residents",true);
        if(year==0)link(body,"layers","Change scenario",()->show(SETTINGS));
        if(last!=null) {
            text(body,last.actor+" chose "+Civilization.POLICY[last.policy],18,ink,true,15);
            sub(body,nowDynamic()?"Tap a measure to compare policies for year "+year+" alone.":"Select a measure to compare all four policies.",4);
        } else sub(body,Civilization.DESCRIPTIONS[society.setting],14);
        Civilization.State now=society.current();
        if(now.generations!=null)families(now.generations);
        LinearLayout stats=row(body,14);
        stat(stats,"In poverty",String.valueOf(now.poor),0,last!=null);
        gap(stats,8);
        stat(stats,"Harm incidents",last!=null?String.valueOf(now.harm):"—",1,last!=null);
        if(now.coupled) {
            LinearLayout needs=row(body,8);
            stat(needs,"Hungry",""+now.hunger,3,last!=null);gap(needs,8);
            stat(needs,"Sick",""+now.illness,5,last!=null);
            LinearLayout labor=row(body,8);
            stat(labor,"Out of work",""+now.unemployed,4,last!=null);gap(labor,8);
            stat(labor,"Mean skill",now.skillPercent()+"%",6,last!=null);
            sub(body,"Food trade "+trade+"%   ·   Clinics "+care+"% of safety funds",10);
            if(last!=null) {
                LinearLayout unmet=row(body,8);
                stat(unmet,"Behind on bills",""+now.behind,8,true);gap(unmet,8);
                stat(unmet,"Missed care",""+now.missedCare,9,true);
                LinearLayout poverty=card(body,10,14);
                text(poverty,now.chronic+" in persistent poverty",16,ink,true,0);
                sub(poverty,"Below 3 savings units for at least three readings in a row, including the starting year.",5);
                text(poverty,now.entered+" entered poverty   ·   "+now.escaped+" left",14,accent,true,8);
                StringBuilder events=new StringBuilder();
                for(int c=0;c<3;c++){
                    Economy.Region area=now.regions[c];
                    if(area.recession)events.append("Country ").append(c+1).append(" · recession\n");
                    if(area.drought||area.wave) events.append("Country ").append(c+1)
                        .append(area.drought&&area.wave?" · drought and illness wave":area.drought?" · drought":" · illness wave").append("\n");
                }
                if(events.length()>0) text(body,events.toString().trim(),14,amber,true,12);
            }
        }
        if(last!=null){
            int prior=year==1?new Civilization(seed,society.setting,trade,care).current().poor:years.get(year-2).poor;
            int diff=now.poor-prior;
            text(body,diff==0?"Poverty count unchanged":Math.abs(diff)+(diff<0?" fewer":" more")+" in poverty since last year",14,diff>0?amber:accent,true,12);
            comparison(last);
            link(body,"history","Year by year",()->show(LOG));
            if(ready())action(body,"chat","Discuss this year",false,12,()->{
                remember();chats.fresh();chats.current.world=last.report;
                chats.current.summary="Year "+year+"   ·   "+now.poor+" people in poverty   ·   "+now.harm+" harm incidents\n\n"
                    +now.trapped+" among "+now.cohortName()+" remain in poverty."+now.familyFacts();
                chats.current.draft="Who lost out in year "+year+"? Suggest an alternative and explain its tradeoff.";show(CHAT);
            });
            link(body,"trend","View forecast and countries",()->show(DETAILS));
        }
        priority=caption(body,"YEAR "+(year+1)+(ready()?"  /  PRIORITY":"  /  DECISION"),19);
        if(ready()||now.coupled){
            LinearLayout field=card(body,9,12);
            input=field(goal,"What should change next year?",4,320);
            put(field,input,FULL,WRAP,0);
            if(!ready()){
                sub(body,"No model needed. Try one goal in English, such as “Reduce poverty”. Check the suggested label.",9);
                action(body,"star","Read goal offline",false,12,()->plan(true));
            } else if(selected==0&&now.coupled){
                sub(body,"AIdealAI adapter  ·  Describe your priority in English. Check the interpretation before running a year.",9);
                action(body,"star","Interpret my goal",true,12,()->plan(true));
            } else {
                if(selected==0){
                    LinearLayout caution=card(body,10,14);
                    caution.setBackground(box(warm,16,0));
                    text(caution,"Check the choice yourself",16,amber,true,0);
                    text(caution,"In 80 test votes this model always chose the first option, even when the goal changed.",14,amber,false,6);
                }
                action(body,"star","Let AI choose",selected!=0,12,this::vote);
            }
        }
        if(now.coupled) action(body,"trend","Compare five years",!ready(),10,()->plan(false));
        action(body,"balance","Choose a policy myself",!now.coupled&&(!ready()||selected==0),10,()->{hideKeys();show(PICK);});
        if(now.coupled&&(!ready()||selected!=0))
            link(body,"star","Goal adapter  ·  Qwen3 0.6B",()->show(MODELS));
        if(!ready()&&!now.coupled)link(body,"layers","Get a model for AI decisions",()->show(MODELS));
        if(last==null)countries();
        if(last!=null){
            link(body,"again","Undo last year",()->{
                years.remove(years.size()-1);
                society=new Civilization(seed,society.setting,trade,care);for(Year y:years)society.enact(y.policy);
                metric=0;show(WORLD);
            });
            link(body,null,"Reset world",()->confirm("Start at year 0?","This clears the simulation. Chats stay in your history.","Reset",()->{
                years.clear();society=new Civilization(seed,society.setting,trade,care);metric=0;show(WORLD);
            }));
        }
        line(body,12);
        link(body,"book","How the simulation works",()->alert("About this world",
            society.current().generations!=null?
            "Households share earnings, bills and savings. Poverty means fewer than three savings units per person. Children learn more slowly under hunger and hardship. Work begins at 18 and retirement at 66. Young adults can move out with part of the household savings. Families may change countries in response to jobs, trust, hunger and rents.\n\nA 23% levy funds education, prevention, clinics and household support. Poor families and dependents carry extra weight. Food prices respond to harvests and trade. These invented rules demonstrate possible effects and cannot predict real outcomes.":
            society.current().coupled?
            "Each country has 100 residents. Harvests feed local markets and trading partners. Grain left over can spoil. If prices rise, low savings can mean missed meals. Hunger and untreated illness make work harder to find.\n\n23% of income funds safety, education and grants. "+care+"% of safety funds go to clinics. Households share 55% of net earnings and grants. Unpaid bills carry over with interest. Education raises future skills. Poverty means savings below three units. Low trust raises risk.\n\nThese are invented relationships. Compare five years to test an assumption. You decide whether to advance one year. The world lasts for this session.":
            "Each country starts with 100 people. Savings and opportunities differ. A yearly shock hits one country. Each policy divides the same tax revenue between safety, education and income support.\n\nSafety spending lowers the chance of a harm incident by assumption. Education increases future earning power. People with fewer than three savings units count as poor.\n\nThe AI sees 16 trials, then picks one policy. The final year uses a separate draw. These fictional results cannot predict real policy effects."));
        link(body,"earth","Other research and villages",()->startActivity(new Intent(this,DashboardActivity.class)));
    }
    private void stat(LinearLayout parent,String label,String value,int index,boolean interactive){
        boolean active=interactive&&metric==index;
        LinearLayout tile=put(parent,stack(false),0,WRAP,0);
        tile.setBackground(box(active?tint:surface,17,active?accent:stroke));inset(tile,13,12);
        text(tile,label,13,active?accent:muted,true,0);
        TextView number=text(tile,value,26,ink,true,3);
        number.setTypeface(Typeface.DEFAULT_BOLD);
        if(interactive) {
            tile.setSelected(active);
            click(tile,()->{metric=index;show(WORLD);});
        }
    }
    private void countries(){
        LinearLayout chart=card(body,13,16);
        text(chart,"Poverty by country",17,ink,true,0);
        countryRows(chart);
    }
    private void countryRows(LinearLayout chart){
        int[] colors={accent,blue,amber};
        Civilization.State now=society.current();
        for(int i=0;i<3;i++){
            LinearLayout l=row(chart,11);
            text(l,"Country "+(i+1),14,muted,false,0);
            put(l,type(now.hardship[i]+" / "+now.countrySize(i),14,ink,true),WRAP,WRAP,0);
            meter(chart,now.hardship[i],now.countrySize(i),colors[i],5);
        }
    }
    private void comparison(Year latest){
        LinearLayout chart=card(body,13,15);
        text(chart,metric==6?"Average skill (%)":metric==8?"Residents behind on bills":metric==9?"Residents who missed care":BURDEN[metric],17,ink,true,0);
        text(chart,(metric==6?"Higher":"Lower")+" is better   ·   Year "+society.year(),13,muted,false,4);
        int[] values=new int[4]; int max=1,best=0;
        for(int i=0;i<4;i++){
            Civilization.State result=society.outcome(i);
            values[i]=result.measures()[metric];
            if(metric==6?values[i]>values[best]:values[i]<values[best])best=i;
            max=Math.max(max,values[i]);
        }
        for(int i=0;i<4;i++){
            boolean chosen=i==latest.policy;
            LinearLayout l=row(chart,12);
            if(chosen){icon(l,"check",accent,0,16,15);gap(l,5);}
            text(l,Civilization.POLICY[i],14,chosen?accent:muted,chosen,0);
            put(l,type(""+values[i],15,ink,true),WRAP,WRAP,0);
            meter(chart,values[i],max,chosen?accent:(night?0xff617b7b:0xffadbfba),5);
        }
        line(chart,15);
        int extra=values[latest.policy]-values[best];
        String description=extra==0?"The selected policy matched the lowest count this year.":
            Civilization.POLICY[best]+" had "+extra+(metric==0?" fewer people in poverty.":" fewer harm incidents.");
        if(metric>1) description=extra==0?"The selected policy matched the best result this year.":
            Civilization.POLICY[best]+(metric==6?" raised average skill by "+(-extra)+" more percentage points.":" had "+extra+" fewer people affected.");
        text(chart,description,14,extra!=0?amber:accent,true,11);
    }
    private void details(Year y){
        title(body,"Year "+society.year()+" in detail");
        text(body,Civilization.POLICY[y.policy],18,accent,true,7);
        sub(body,"Compare the average of 16 trials with the outcome of this simulated year.",6);
        Civilization.State now=society.current();
        LinearLayout panel=card(body,14,15);
        LinearLayout key=row(panel,0);
        text(key,"Measure",13,muted,true,0);
        put(key,type("Forecast",13,muted,true),WRAP,WRAP,0);gap(key,15);
        put(key,type("Actual",13,accent,true),WRAP,WRAP,0);
        String[] names={"In poverty","Harm incidents","Still poor among the 100 who started with least","Hungry","Out of work","Sick","Mean skill (%)",
            "Persistent poverty","Behind on bills","Missed care","Entered poverty","Left poverty"};
        if(now.generations!=null)names[2]="Still poor among those born or initially poor";
        int[] actual=now.measures();
        for(int i=0;i<actual.length;i++) {
            line(panel,12);LinearLayout r=row(panel,12);
            text(r,names[i],14,ink,false,0);
            TextView predicted=put(r,type(""+y.forecast[i],16,muted,true),58,WRAP,0);
            predicted.setGravity(Gravity.CENTER);
            TextView value=put(r,type(""+actual[i],16,accent,true),48,WRAP,0);
            value.setGravity(Gravity.CENTER);
        }
        countries();
        if(now.coupled) for(int c=0;c<3;c++){
            Economy.Region r=now.regions[c];
            LinearLayout area=card(body,12,15);
            text(area,"Country "+(c+1),17,ink,true,0);
            text(area,r.hungry+" hungry   ·   "+r.sick+" sick   ·   "+r.jobless+" out of work",14,accent,true,7);
            Generations g=now.generations;
            if(g!=null)sub(area,g.families[c]+" households   ·   "+g.housing[c]+" homes   ·   "+g.building[c]+" due next year\n"
                +g.enrolled[c]+" of "+g.students[c]+" at school   ·   "+g.seats[c]+" places",7);
            if(g!=null)sub(area,g.size[c]+" residents   ·   "+g.inflow[c]+" arrived   ·   "+g.outflow[c]+" left",6);
            sub(area,"Harvest "+number(r.crop)+"   ·   "+(r.trade<0?"Sent ":"Received ")+number(Math.abs(r.trade))
                +"\nFood reserves "+number(r.reserve)+"   ·   Price "+number(r.price)
                +"\nClinic visits "+r.treated+" of "+r.patients+" needed"
                +"\nJobs filled "+((g==null?100:g.workers[c])-r.jobless)+" of "+r.jobs+"   ·   Rent index "+number(r.rent)
                +"\nBehind on bills "+r.behind+"   ·   Written off "+number(r.writeOff)
                +"\nTaxes "+number(r.tax)+"   ·   Budget "+number(r.funds)
                +"\nTrust "+Math.round(100*r.trust)+"%",8);
        }
        action(body,"back","Back to results",false,14,()->show(WORLD));
    }
    private void policies(){
        title(body,"Choose a policy");
        sub(body,"Year "+(society.year()+1)+"  ·  Each policy divides the same tax revenue. Pooled funds are shared across borders.",6);
        caption(body,"TAP A POLICY TO RUN THE YEAR",20);
        for(int i=0;i<4;i++){
            final int policy=i;
            double[] b=Civilization.BUDGET[i];
            int[] estimates=society.forecast(i);
            LinearLayout panel=card(body,10,15);
            LinearLayout h=row(panel,0);
            text(h,Civilization.POLICY[i],17,ink,true,0);
            icon(h,"right",accent,0,20,18);
            text(panel,Math.round(b[0]*100)+"% of revenue pooled",14,accent,true,5);
            LinearLayout bar=row(panel,11);
            int[] colors={blue,amber,accent};
            double[] amounts={b[1],b[2],1-b[1]-b[2]};
            String[] labels={"Safety","Education","Support"};
            LinearLayout legend=row(panel,7);
            for(int j=0;j<3;j++){
                if(j>0)gap(bar,2);
                View slice=put(bar,new View(this),0,8,0);
                ((LinearLayout.LayoutParams)slice.getLayoutParams()).weight=(float)amounts[j];
                slice.setBackground(box(colors[j],3,0));
                TextView item=text(legend,labels[j]+"\n"+Math.round(amounts[j]*100)+"%",13,colors[j],true,0);
                item.setGravity(Gravity.CENTER);
            }
            line(panel,12);
            text(panel,"Forecast    "+estimates[0]+" in poverty   ·   "+estimates[1]+" harms",13,muted,true,10);
            if(estimates.length>3) sub(panel,estimates[3]+" hungry   ·   "+estimates[4]+" out of work\n"+estimates[5]+" sick   ·   "+estimates[6]+"% mean skill\n"+estimates[8]+" behind on bills   ·   "+estimates[9]+" missed care",7);
            click(panel,()->advance(policy,"You"));
        }
        sub(body,"Forecasts average 16 fictional trials. Your year uses a separate draw. You can undo it.",14);
    }
    private boolean nowDynamic(){return society.setting==Generations.SETTING;}
    private void generationComparison(Year last){
        Generations.Path own=last.comparison[last.policy];
        LinearLayout chart=card(body,12,15);
        text(chart,"Years "+own.first+"–"+(own.first+24),18,ink,true,0);
        sub(chart,own.births+" births   ·   "+own.deaths+" deaths   ·   "+own.moves+" moves",7);
        caption(chart,"CHILD POVERTY OVER 25 YEARS",16);
        sub(chart,"Share of all childhood years spent below the poverty line. Each policy starts with the same families and runs for the full period.",6);
        for(Generations.Path path:last.comparison){
            LinearLayout r=row(chart,12);
            boolean selected=last.policy==path.policy;
            text(r,Civilization.POLICY[path.policy],14,selected?accent:ink,selected,0);
            put(r,type(path.children==0?"—":path.childRate()+"%",14,ink,true),WRAP,WRAP,0);
            meter(chart,path.childRate(),100,selected?accent:blue,5);
            sub(chart,(path.pupils>0?Math.round(100.*path.places/path.pupils)+"% school attendance   ·   ":"")+path.delays+" repeat waits for care",5);
            sub(chart,"At the end, "+path.above+" of "+path.adults+" adults born poor in this run are above the line.",5);
        }
        sub(chart,"Counts can differ because family size and survival change. This is one simulated history.",12);
    }
    private void families(Generations g){
        LinearLayout panel=card(body,14,15);
        text(panel,g.homes.size()+" households",18,ink,true,0);
        LinearLayout band=row(panel,12);
        int[] counts={g.children,g.workersTotal,g.seniors};
        int[] colors={blue,accent,amber};
        String[] ages={"Children","Ages 18–65","Retired"};
        for(int i=0;i<3;i++){
            if(counts[i]>0){
                View slice=put(band,new View(this),0,9,0);
                ((LinearLayout.LayoutParams)slice.getLayoutParams()).weight=counts[i];
                slice.setBackground(box(colors[i],2,0));
            }
        }
        LinearLayout legend=row(panel,8);
        for(int i=0;i<3;i++)text(legend,ages[i]+"\n"+counts[i],13,colors[i],true,0);
        if(society.year()>0)sub(panel,g.births+" births   ·   "+g.deaths+" deaths   ·   "+g.moved+" moved countries",10);
        line(panel,12);
        text(panel,g.poorChildren+" of "+g.children+" children in poverty",16,ink,true,12);
        meter(panel,g.poorChildren,g.children,amber,8);
        if(g.firstAdults==0)sub(panel,"Follow children born into poverty from year 1. At 18, their progress appears here.",10);
        else{
            text(panel,g.escapedOrigin+" of "+g.firstAdults+" adults born poor in this run are now above the poverty line",15,ink,true,12);
            meter(panel,g.escapedOrigin,g.firstAdults,accent,8);
        }
        if(society.year()>0){
            line(panel,14);caption(panel,"SCHOOLS AND CARE",12);
            text(panel,g.inSchool+" of "+g.schoolAge+" school-age children attended",16,ink,true,7);
            meter(panel,g.inSchool,g.schoolAge,blue,7);
            sub(panel,g.displaced+" households sharing housing   ·   "+g.waitingAgain+" residents missed care again",8);
            sub(panel,g.caregivers+" workers reduced hours for care   ·   "+number(g.pensions)+" paid in pensions",6);
        }
        if(!years.isEmpty()&&years.get(years.size()-1).comparison!=null)
            generationComparison(years.get(years.size()-1));
        link(body,"trend","Compare 1, 10 and 50 years",()->{
            hideKeys();
            new AlertDialog.Builder(this).setTitle("Test a policy without advancing time")
                .setItems(Civilization.POLICY,(dlg,p)->{
                    Civilization snapshot=new Civilization(society);
                    task("Comparing 16 possible futures…",()->{
                        String result=Horizon.compare(snapshot,p,this::stopped);
                        return ()->new AlertDialog.Builder(this).setTitle("Possible futures")
                            .setMessage(result).setPositiveButton("Close",null).show();
                    },this::say);
                }).show();
        });
        action(body,"trend","Run 25 years",true,12,()->{
            hideKeys();
            new AlertDialog.Builder(this).setTitle("Hold one policy for 25 years")
                .setItems(Civilization.POLICY,(dlg,p)->decades(p)).show();
        });
    }
    private void decades(int policy){
        Civilization run=new Civilization(society);
        task("Following families…",()->{
            ArrayList<Year> batch=new ArrayList<>();
            Generations.Path[] paths=new Generations.Path[4];
            for(int p=0;p<4;p++){
                if(stopped())throw new CancellationException();
                paths[p]=new Generations.Path(run,p);
            }
            for(int i=0;i<25;i++){
                if(stopped())throw new CancellationException();
                update("Following families  ·  "+(i+1)+" / 25");
                batch.add(simulate(run,policy,"You"));
            }
            batch.get(24).comparison=paths;
            return ()->{society=run;years.addAll(batch);metric=0;show(WORLD);};
        },this::say);
    }
    private void advance(int pick,String actor){
        years.add(simulate(society,pick,actor));metric=0;show(WORLD);
    }
    private Year simulate(Civilization society,int pick,String actor){
        int[] forecast=society.forecast(pick);
        String report=actor+" chose "+Civilization.POLICY[pick]+" in "+Civilization.SETTINGS[society.setting]+"\n"+society.enact(pick);
        Year record=new Year(pick,actor,forecast,report);
        record.poor=society.current().poor; record.harm=society.current().harm; record.lowest=society.current().trapped;
        record.hungry=society.current().hunger;record.sick=society.current().illness;record.unemployed=society.current().unemployed;
        record.behind=society.current().behind;record.missed=society.current().missedCare;record.chronic=society.current().chronic;
        record.population=society.current().people();record.cohort=society.current().cohort();
        Generations g=society.current().generations;
        if(g!=null){
            record.births=g.births;record.deaths=g.deaths;record.moved=g.moved;
            record.children=g.children;record.poorChildren=g.poorChildren;
        }
        return record;
    }
    private String number(double x){return String.format(Locale.US,"%.1f",x);}
    private void plan(boolean infer){
        hideKeys();
        final String request=infer?input.getText().toString().trim():"";
        if(infer&&request.isEmpty()){say("Set a priority first.");return;}
        final boolean localWords=infer&&!ready();
        task(infer?"Reading your priority…":"Projecting five years…",()->{
            double[] scores=null;
            if(infer){
                scores=localWords?GoalWords.scores(request):GoalAdapter.scores(engine().goalInput(request,this::stopped),request);
                if(scores==null)throw new IllegalArgumentException("Try another English goal or select Compare five years.");
            }
            final double[] resultScores=scores;
            if(stopped())throw new CancellationException();
            Outlook result=new Outlook(society);
            return ()->{
                projection=result;
                adapted=infer;
                wordsOnly=localWords;
                focus=interpreted=infer?GoalAdapter.best(resultScores):7;
                close=infer&&GoalAdapter.closeCall(resultScores);
                show(PLAN);
            };
        },this::say);
    }
    private void planner(){
        title(body,"Five-year outlook");
        sub(body,"Years "+(society.year()+1)+"–"+(society.year()+5)+"   ·   "+Civilization.SETTINGS[society.setting]+"   ·   Seed "+seed,6);
        if(adapted){
            caption(body,wordsOnly?"OFFLINE WORD MATCH":"AIDEALAI  /  QWEN3 0.6B",15);
            text(body,"“"+goal.trim()+"”",16,ink,false,6);
            text(body,"Interpreted as "+GoalAdapter.LABELS[interpreted],16,accent,true,8);
            sub(body,wordsOnly?"Matched by wording only. Review the goal below.":close?"Two goals scored close together. Check the interpretation.":"Check the goal before running the year.",5);
        }
        action(body,"balance","Goal  ·  "+GoalAdapter.LABELS[focus],false,13,()->
            new AlertDialog.Builder(this).setTitle("Compare a priority")
                .setItems(GoalAdapter.LABELS,(dlg,which)->{focus=which;show(PLAN);}).show());
        int pick=projection.best(focus), runner=pick==0?1:0;
        for(int p=0;p<4;p++)if(p!=pick&&projection.mean[p][focus]<projection.mean[runner][focus])runner=p;
        LinearLayout panel=card(body,14,15);
        text(panel,focus==2&&society.setting==Generations.SETTING?"Still poor among those born or initially poor":BURDEN[focus],18,ink,true,0);
        sub(panel,"Annual average per 100   ·   Lower is better",4);
        double max=1;
        for(int p=0;p<4;p++)max=Math.max(max,projection.mean[p][focus]);
        for(int p=0;p<4;p++){
            LinearLayout line=row(panel,13);
            text(line,Civilization.POLICY[p],15,p==pick?accent:ink,p==pick,0);
            put(line,type(number(projection.mean[p][focus]),16,ink,true),WRAP,WRAP,0);
            meter(panel,(int)Math.round(100*projection.mean[p][focus]/max),100,p==pick?accent:blue,5);
            text(panel,"Trial range  "+number(projection.low[p][focus])+" – "+number(projection.high[p][focus]),13,muted,false,4);
        }
        boolean tied=projection.mean[pick][focus]==projection.mean[runner][focus];
        text(body,tied?"Several policies tie for the lowest average.":Civilization.POLICY[pick]+" beat "+Civilization.POLICY[runner]+" in "+projection.wins(pick,runner,focus)+" of 16 paired trials.",16,ink,true,15);
        sub(body,"Each trial holds one policy for five years with the same shocks across alternatives. The next year uses a fresh draw. Values are rounded.",8);
        if(focus==7)sub(body,"Balance gives equal weight to poverty, harms, poverty in the disadvantaged group, hunger, unemployment, illness and the skill gap.",7);
        if(!tied) action(body,"arrow","Run one year  ·  "+Civilization.POLICY[pick],true,16,()->advance(pick,"You"));
        link(body,"layers",tied?"Choose among policies":"Choose another policy",()->show(PICK));
        link(body,"back","Back without changes",()->show(WORLD));
    }
    private void vote(){
        hideKeys(); goal=input.getText().toString().trim();
        if(goal.isEmpty()){say("Set a priority first.");return;}
        task("Comparing four policies…",()->{
            String forecast=society.ballot(goal);
            int policy=engine().choose(forecast,this::stopped);
            return ()->advance(policy,"AI");
        },this::say);
    }
    private void principles(){
        title(body,"Your ideals");
        sub(body,"Guide chat and direct AI votes. The goal adapter uses only the English priority you type.",6);
        LinearLayout p=card(body,17,16);
        LinearLayout h=row(p,0);icon(h,"ideals",accent,tint,32,17);gap(h,9);
        text(h,"Guiding principles",16,ink,true,0);
        input=field(editing,"What matters to you?",13,750);
        input.setGravity(Gravity.TOP|Gravity.START);input.setMinLines(4);
        put(p,input,FULL,WRAP,8);
        LinearLayout foot=row(p,6);
        TextView n=text(foot,editing.length()+" / 750",13,muted,false,0);
        TextView reset=put(foot,type("Restore default",14,accent,true),WRAP,44,0);
        reset.setGravity(Gravity.CENTER);click(reset,()->confirm("Restore default principles?","You can review the text before saving.","Restore",()->input.setText(LocalAI.IDEALS)));
        input.addTextChangedListener(new TextWatcher(){
            public void beforeTextChanged(CharSequence s,int start,int count,int after){}
            public void onTextChanged(CharSequence s,int start,int before,int count){n.setText(s.length()+" / 750");}
            public void afterTextChanged(Editable e){}
        });
        action(body,"check","Save principles",true,14,()->{
            String s=input.getText().toString().trim();
            if(s.isEmpty()){say("Add at least one principle.");return;}
            values=editing=s;prefs.edit().putString("ideals",s).apply();
            hideKeys();say("Principles saved on this phone.");newChat();
        });
        sub(body,"Saving starts a new chat. These instructions guide replies, but the model can ignore them.",10);
        caption(body,"ADD A PRINCIPLE",24);
        for(String s:new String[]{"Challenge my assumptions.","Show how decisions affect the least wealthy.","Explain both sides in plain language."}){
            LinearLayout choice=row(body,8);inset(choice,13,10);
            choice.setBackground(box(surface,14,stroke));choice.setMinimumHeight(dp(48));
            text(choice,s,15,ink,false,0);gap(choice,8);icon(choice,"plus",accent,0,19,17);
            click(choice,()->{
                if(input.getText().toString().contains(s)){say("Already included.");return;}
                String add=(input.length()==0?"":"\n")+s;
                if(input.length()+add.length()>750){say("Shorten your text first.");return;}
                input.append(add);input.setSelection(input.length());scroll.smoothScrollTo(0,0);
            });
        }
    }
    private String downloadLabel(Weights w){
        return (w.partial(dir).length()>0?"Resume":"Download")+"  ·  "+w.space();
    }
    private void scenarios(){
        title(body,"Choose a world");
        sub(body,"Each scenario starts at year zero. Reuse a seed to compare the same starting conditions.",8);
        link(body,"again","Change seed  ·  "+seed,()->{
            seed=seed==9999?1:seed+1;
            society=new Civilization(seed,society.setting,trade,care);show(SETTINGS);
        });
        caption(body,"CONNECTED WORLD SETTINGS",18);
        sub(body,"Tap to change how much spare food crosses borders and how much of each safety budget goes to clinics. The rest funds prevention.",6);
        link(body,"layers","Food trade  ·  "+trade+"%",()->{
            trade=trade==65?100:trade==100?0:65;
            society=new Civilization(seed,society.setting,trade,care);show(SETTINGS);
        });
        link(body,"balance","Clinic share  ·  "+care+"%",()->{
            care=care==50?80:care==80?20:50;
            society=new Civilization(seed,society.setting,trade,care);show(SETTINGS);
        });
        for(int n=0;n<Civilization.SETTINGS.length;n++){
            final int i=n==0?7:n<=4?n+2:n-5;
            if(n==0||n==5)caption(body,n==0?"CONNECTED ECONOMIES":"CLASSIC SCENARIOS",18);
            final int id=i;
            LinearLayout tile=card(body,14,16);
            text(tile,Civilization.SETTINGS[i],19,ink,true,0);
            sub(tile,Civilization.DESCRIPTIONS[i],7);
            action(tile,"arrow","Start "+Civilization.SETTINGS[i],i==society.setting,14,()->{
                society=new Civilization(seed,id,trade,care);metric=0;show(WORLD);
            });
        }
    }
    private void timeline(){
        title(body,"Year by year");
        sub(body,Civilization.SETTINGS[society.setting]+"  ·  Most recent first",7);
        for(int i=years.size()-1;i>=0;i--){
            Year y=years.get(i);
            LinearLayout panel=card(body,12,16);
            caption(panel,"YEAR "+(i+1),0);
            text(panel,y.actor+" chose "+Civilization.POLICY[y.policy],18,ink,true,6);
            text(panel,y.poor+" in poverty   ·   "+y.harm+" harm incidents",15,ink,false,9);
            meter(panel,y.poor,y.population,blue,8);
            if(society.setting==Generations.SETTING)sub(panel,y.population+" residents   ·   "+y.births+" births   ·   "+y.deaths+" deaths\n"+y.moved+" moved countries   ·   "+y.poorChildren+" of "+y.children+" children poor",8);
            if(society.current().coupled) sub(panel,y.hungry+" hungry   ·   "+y.sick+" sick   ·   "+y.unemployed+" out of work\n"+y.behind+" behind on bills   ·   "+y.missed+" missed care\n"+y.chronic+" in persistent poverty",8);
            sub(panel,y.lowest+" of "+y.cohort+(society.setting==Generations.SETTING?" born or initially poor":" lowest starters")+" still in poverty",9);
            meter(panel,y.lowest,y.cohort,amber,8);
            if(y.comparison!=null)generationComparison(y);
        }
        link(body,"back","Back to results",()->show(WORLD));
    }
    private void guide(){
        title(body,"Compare models");
        sub(body,"Choose by storage and memory. A bigger model can still misread a priority.",8);
        String[] uses={"Smallest download","Everyday chat","More detailed replies","High memory use"};
        for(int i=0;i<4;i++){
            Weights w=Weights.ALL[i]; LinearLayout panel=card(body,10,14);
            LinearLayout h=row(panel,0);
            text(h,w.label,17,ink,true,0);
            put(h,type(w.space(),14,ink,true),WRAP,WRAP,0);
            meter(panel,(int)(w.size/1000000),5028,i==suggested?accent:blue,9);
            sub(panel,uses[i]+(i==suggested?"  ·  Suggested here":""),7);
        }
        sub(body,"Bars compare download sizes. The app checks the file before loading it. Leave extra space for Android.",12);
        action(body,"layers","Choose a model",true,14,()->show(MODELS));
        caption(body,"POLICY TEST  /  DESKTOP",24);
        text(body,"World goal adapter",20,ink,true,6);
        sub(body,"On 120 English examples, Qwen3 0.6B recognized 36 goals on its own, 84 with version 0.004 and 105 with this one. Health scored 29/30 and poverty 27/30. Check the goal before acting.",8);
        text(body,"Direct votes without the adapter",20,ink,true,16);
        sub(body,"One fictional world, four goals and four answer orders. Each bar counts correct choices out of 16. This small test does not measure chat quality.",8);
        LinearLayout chart=card(body,12,14);
        String[] names={"Qwen3 0.6B","Qwen3 1.7B","Qwen3 4B","Qwen3 8B","Falcon H1 1.5B","Olmo 3 7B"};
        int[] hits={4,4,11,8,2,12};
        for(int i=0;i<names.length;i++){
            if(i==4){line(chart,18);caption(chart,"RESEARCH ONLY",14);}
            LinearLayout entry=row(chart,i==0?0:14);
            text(entry,names[i],15,ink,true,0);
            put(entry,type(hits[i]+" / 16",14,muted,true),WRAP,WRAP,0);
            meter(chart,hits[i],16,i<4?accent:blue,7);
        }
        text(body,"In a separate five-world check, Qwen3 0.6B chose the first option 80 times out of 80. Compare policies yourself before trusting a vote.",15,amber,true,14);
    }
    private void models(){
        title(body,"Local models");
        sub(body,"Choose one download. You can switch later.",6);
        link(body,"balance","Compare models",()->show(GUIDE));
        LinearLayout space=row(body,15);space.setBackground(box(tint,15,0));inset(space,13,13);
        icon(space,"phone",accent,0,21,20);gap(space,9);
        String memory=ram>0?String.format(Locale.US,"%.1f GB RAM   ·   ",ram/1e9):"";
        text(space,memory+String.format(Locale.US,"%.1f GB free storage",dir.getUsableSpace()/1e9),14,accent,true,0);
        String[] descriptions={"Tuned for World goals, English and Hebrew chat. Turn off chat tuning to compare replies.","Lightweight conversation on smaller phones.","Most matches among the four phone models in our small desktop test.","Largest option. Requires substantial free memory."};
        for(int k=0;k<Weights.ALL.length;k++){
            int i=k; Weights w=Weights.ALL[i]; boolean active=i==selected&&w.ready(dir),recommended=i==suggested;
            LinearLayout panel=card(body,12,15);
            if(active||recommended)panel.setBackground(box(surface,20,accent));
            LinearLayout top=row(panel,0);icon(top,"layers",active?accent:muted,active?tint:bg,32,18);gap(top,9);
            text(top,w.label,17,ink,true,0);gap(top,3);
            if(active||recommended)tag(top,active?"Active":"Suggested",accent,tint);
            else if(w.ready(dir))tag(top,"Installed",accent,tint);
            else put(top,type(w.space(),13,muted,true),WRAP,WRAP,0);
            sub(panel,descriptions[i],8);
            if(i==0){
                boolean enabled=prefs.getBoolean("adaptChat",true);
                action(panel,"chat","Chat adapter  ·  "+(enabled?"On":"Off"),false,10,()->{
                    prefs.edit().putBoolean("adaptChat",!enabled).apply();show(MODELS);
                });
                if(enabled){
                    boolean trial=prefs.getBoolean("trial8",false);
                    action(panel,"chat","Version  ·  "+(trial?"0.008 trial":"0.007 stable"),false,8,()->{
                        prefs.edit().putBoolean("trial8",!trial).apply();show(MODELS);
                    });
                    sub(panel,"Tap to switch. The trial improved some reasoning scores but scored slightly worse on Hebrew.",7);
                }
            }
            if(w.partial(dir).length()>0){
                int pct=(int)Math.min(100,100*w.partial(dir).length()/w.size);
                meter(panel,pct,100,accent,9);
                text(panel,pct+"% saved on this phone",14,accent,true,5);
            }
            LinearLayout actions=row(panel,9);
            LinearLayout main=put(actions,stack(false),0,WRAP,0);
            String label=w.ready(dir)?(active?"Open chat":"Use model")+"  ·  "+w.space():downloadLabel(w);
            action(main,w.ready(dir)?"chat":"download",label,active||recommended,0,()->{
                if(w.ready(dir))select(i);else askInstall(i);
            });
            if(w.file(dir).exists()||w.partial(dir).exists())tool(actions,"delete","Remove "+w.label,()->remove(i));
        }
        sub(body,"AIdealAI 0.008  ·  Qwen3  ·  Q4_K_M\nModels from Qwen and Unsloth on Hugging Face. Local inference by llama.cpp.",20);
    }
    private void select(int i){
        if(i!=selected)worker.execute(this::unload);
        selected=i;prefs.edit().putInt("model",i).apply();show(CHAT);
    }
    private void askInstall(int i){
        if(i>0&&!android.os.Process.is64Bit()){say("Use Qwen3 0.6B on a 32-bit phone.");return;}
        Weights w=Weights.ALL[i];
        String caution=i>suggested?"This model may exceed your phone’s memory. ":"";
        confirm("Download "+w.label+"?",caution+"Use Wi-Fi and keep the app open. The "+w.space()+" file comes from Hugging Face. You can pause and resume it.",
            w.partial(dir).length()>0?"Resume":"Download",()->task("Starting download…",()->{
                w.install(dir,this::stopped,this::update);return ()->select(i);
            },e->{show(MODELS);say(e);}));
    }
    private void remove(int i){
        Weights w=Weights.ALL[i];
        confirm("Remove "+w.label+"?","This deletes its model file and any partial download. Your chats stay available.","Remove",()->
            task("Removing…",()->{
                if(loaded==i)unload();
                for(File f:new File[]{w.file(dir),w.partial(dir)})
                    if(f.exists()&&!f.delete())throw new java.io.IOException("Could not remove file.");
                return ()->{
                    if(i==selected)for(int j=0;j<Weights.ALL.length;j++)if(Weights.ALL[j].ready(dir)){
                        selected=j;prefs.edit().putInt("model",j).apply();break;
                    }
                    show(MODELS);
                };
            },this::say));
    }
    private void confirm(String title,String note,String accept,Runnable run){
        new AlertDialog.Builder(this,dialogTheme()).setTitle(title).setMessage(note)
            .setNegativeButton("Cancel",null).setPositiveButton(accept,(d,i)->run.run()).show();
    }
    private void alert(String title,String note){
        new AlertDialog.Builder(this,dialogTheme()).setTitle(title).setMessage(note).setPositiveButton("Done",null).show();
    }
    private void taskBar(){
        notice=put(root,stack(false),FULL,WRAP,0);
        notice.setBackgroundColor(surface);notice.setPadding(dp(pad),0,dp(8),dp(4));
        LinearLayout line=row(notice,0);
        status=text(line,"",14,accent,true,0);
        status.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        stop=tool(line,"stop","Stop",()->{});
        stop.setOnClickListener(v->{cancelled=true;status.setText("Stopping…");stop.setEnabled(false);});
        progress=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        progress.setProgressTintList(ColorStateList.valueOf(accent));
        progress.setProgressBackgroundTintList(ColorStateList.valueOf(stroke));
        progress.setIndeterminateTintList(ColorStateList.valueOf(accent));
        put(notice,progress,FULL,6,0);notice.setVisibility(View.GONE);
    }
    private void update(String message){
        ui(()->{
            if(cancelled)return;
            int split=message.lastIndexOf(' ');
            if(message.endsWith("%")&&split>0){
                int pct=Integer.parseInt(message.substring(split+1,message.length()-1));
                progress.setIndeterminate(false);progress.setProgress(pct);
            }else progress.setIndeterminate(true);
            status.setText(message);
        });
    }
    private LocalAI engine() throws java.io.IOException {
        if(loaded!=selected){
            unload();Weights w=model();
            if(!w.valid(w.file(dir),this::stopped,this::update))
                throw new java.io.IOException("Weights changed. Remove and download this model again.");
            update("Loading "+w.label+"…");
            ai=new LocalAI(w.file(dir),Math.min(4,Runtime.getRuntime().availableProcessors()));loaded=selected;
        }
        ai.ideals=values;
        boolean trial=tuned()&&prefs.getBoolean("trial8",false);
        ai.chatStrength=tuned()?(trial?TrialWeights.SCALE:ChatWeights.SCALE):0;
        ai.chatIds=trial?TrialWeights.IDS:ChatWeights.IDS;
        ai.chatWeights=trial?TrialWeights.W:ChatWeights.W;
        return ai;
    }
    private boolean stopped(){return cancelled||gone;}
    private void ui(Runnable action){runOnUiThread(()->{if(!gone)action.run();});}
    private interface Job {Runnable execute() throws Exception;}
    private void task(String message,Job job,java.util.function.Consumer<String> failed){
        if(busy)return;
        busy=true;cancelled=false;
        notice.setVisibility(View.VISIBLE);stop.setEnabled(true);progress.setIndeterminate(true);
        status.setText(message);
        if(input!=null)input.setEnabled(false);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        worker.execute(()->{
            Runnable done;
            try{done=job.execute();}
            catch(CancellationException e){done=()->failed.accept("Stopped.");}
            catch(Exception|LinkageError e){done=()->failed.accept("Could not finish. "+e.getMessage());}
            final Runnable result=done;
            ui(()->{
                busy=false;notice.setVisibility(View.GONE);if(input!=null)input.setEnabled(true);
                getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
                if(cancelled)failed.accept("Stopped.");else result.run();
            });
        });
    }
    private void unload(){if(ai!=null)ai.close();ai=null;loaded=-1;}
    @Override protected void onDestroy(){
        gone=true;worker.execute(this::unload);worker.shutdown();super.onDestroy();
    }
    static void fitSystemBars(View root) {
        root.setOnApplyWindowInsetsListener((view,insets)->{
            Insets edge=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
            view.setPadding(edge.left,edge.top,edge.right,edge.bottom);return WindowInsets.CONSUMED;
        });
    }
}

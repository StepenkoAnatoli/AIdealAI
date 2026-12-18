package io.github.stepenkoanatoli.aidealai;

import android.app.Activity;
import android.app.ActivityManager;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.Insets;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.text.InputFilter;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.widget.*;
import java.io.File;
import java.util.ArrayList;
import java.util.Locale;
import java.util.concurrent.CancellationException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/** The network downloader and local inference share one serial worker. */
public final class MainActivity extends Activity {
    private static final int GREEN=0xff104d43, INK=0xff173831, SOFT=0xffe0eee6,
        MUTED=0xff50665e, PAPER=0xfff7f7f1, WHITE=0xffffffff, AMBER=0xffffedc7;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final ArrayList<String[]> messages=new ArrayList<>();
    private SharedPreferences prefs;
    private File dir;
    private int selected, suggested, tab;
    private long ram;
    private String values, draft="", goal="Reduce violence and poverty without neglecting those born with less.", report="", forecasts="";
    private Civilization society=new Civilization(42);
    private ScrollView scroll;
    private LinearLayout body;
    private EditText input;
    private TextView streaming, status;
    private Button stop;
    private boolean busy;
    private volatile boolean cancelled, gone;
    // Worker thread only
    private LocalAI ai;
    private int loaded=-1;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        prefs=getSharedPreferences("settings",MODE_PRIVATE);
        dir=getFilesDir();
        ActivityManager.MemoryInfo mem=new ActivityManager.MemoryInfo();
        getSystemService(ActivityManager.class).getMemoryInfo(mem);
        ram=mem.totalMem;
        suggested=ram>=7000000000L?2:ram>=3300000000L?1:0;
        selected=prefs.getInt("model",suggested);
        if (selected<0 || selected>=Weights.ALL.length) selected=suggested;
        values=prefs.getString("ideals",LocalAI.IDEALS);
        show(0);
    }
    private int dp(int v) { return Math.round(v*getResources().getDisplayMetrics().density); }
    private GradientDrawable card(int color) {
        GradientDrawable d=new GradientDrawable();
        d.setCornerRadius(dp(15)); d.setColor(color); return d;
    }
    private LinearLayout column(boolean row) {
        LinearLayout box=new LinearLayout(this);
        box.setOrientation(row?LinearLayout.HORIZONTAL:LinearLayout.VERTICAL);
        box.setGravity(row?Gravity.CENTER_VERTICAL:Gravity.START);
        return box;
    }
    private LinearLayout.LayoutParams params(int gap) {
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-1,-2);
        p.topMargin=dp(gap); return p;
    }
    private TextView text(LinearLayout box,String s,int size,int color,boolean bold,int gap) {
        TextView t=new TextView(this);
        t.setText(s); t.setTextSize(size); t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setLineSpacing(dp(2),1);
        box.addView(t,params(gap)); return t;
    }
    private TextView title(String s) { return text(body,s,26,INK,true,12); }
    private TextView detail(String s) { return text(body,s,15,MUTED,false,7); }
    private Button button(LinearLayout box,String s,boolean primary,Runnable action) {
        Button b=new Button(this);
        b.setText(s); b.setAllCaps(false); b.setTextSize(15);
        b.setMinWidth(0); b.setMinimumWidth(0);
        b.setMinHeight(dp(48)); b.setGravity(Gravity.CENTER);
        b.setPadding(dp(10),dp(9),dp(10),dp(9));
        b.setTextColor(primary?WHITE:GREEN); b.setBackground(card(primary?GREEN:SOFT));
        b.setOnClickListener(v->{if (!busy) action.run();});
        if (box.getOrientation()==LinearLayout.HORIZONTAL) {
            LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-2,1);
            p.setMargins(dp(2),0,dp(2),0); box.addView(b,p);
        } else box.addView(b,params(9));
        return b;
    }
    private EditText field(String value,String hint,int lines,int max) {
        EditText edit=new EditText(this);
        edit.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_FLAG_MULTI_LINE|InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        edit.setTextSize(16); edit.setHintTextColor(MUTED); edit.setTextColor(INK);
        edit.setFilters(new InputFilter[]{new InputFilter.LengthFilter(max)});
        edit.setHint(hint); edit.setText(value); edit.setSelection(edit.length());
        edit.setMinHeight(dp(48)); edit.setMaxLines(lines);
        edit.setBackground(card(WHITE)); edit.setPadding(dp(12),dp(9),dp(12),dp(9));
        return edit;
    }
    private void hideKeys() {
        getSystemService(InputMethodManager.class).hideSoftInputFromWindow(getWindow().getDecorView().getWindowToken(),0);
    }
    private void show(int page) {
        if (gone) return;
        if (input!=null && tab==0) draft=input.getText().toString();
        if (input!=null && tab==1) goal=input.getText().toString();
        tab=page; input=null; streaming=null;
        LinearLayout root=column(false);
        root.setFocusableInTouchMode(true);
        if (Build.VERSION.SDK_INT>=35) fitSystemBars(root);
        LinearLayout head=column(true);
        head.setPadding(dp(16),dp(10),dp(12),dp(6));
        TextView name=text(head,"AIdealAI   ·   0.001",17,GREEN,true,0);
        name.setLayoutParams(new LinearLayout.LayoutParams(0,-2,1));
        TextView badge=text(head,Weights.ALL[selected].label,13,GREEN,true,0);
        badge.setLayoutParams(new LinearLayout.LayoutParams(-2,-2));
        badge.setBackground(card(SOFT)); badge.setPadding(dp(10),dp(6),dp(10),dp(6));
        badge.setOnClickListener(v->{if(!busy)show(3);});
        root.addView(head,params(0));
        scroll=new ScrollView(this); body=column(false);
        body.setPadding(dp(16),0,dp(16),dp(16));
        scroll.addView(body,new ScrollView.LayoutParams(-1,-2));
        root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));
        if (tab==0) chat();
        if (tab==1) world();
        if (tab==2) principles();
        if (tab==3) models();
        LinearLayout notice=column(true);
        notice.setPadding(dp(16),0,dp(15),0);
        status=text(notice,"",14,GREEN,false,0);
        status.setLayoutParams(new LinearLayout.LayoutParams(0,-2,1));
        stop=button(notice,"Stop",false,()->{});
        stop.setLayoutParams(new LinearLayout.LayoutParams(-2,-2));
        stop.setOnClickListener(v->{cancelled=true; stop.setEnabled(false); status.setText("Stopping…");});
        stop.setVisibility(View.GONE);
        root.addView(notice,params(0));
        if (tab==0 && Weights.ALL[selected].ready(dir)) {
            LinearLayout compose=column(true); compose.setPadding(dp(12),dp(5),dp(12),dp(6));
            input=field(draft,"Ask anything…",4,1800);
            compose.addView(input,new LinearLayout.LayoutParams(0,-2,1));
            Button send=button(compose,"Send",true,this::send);
            LinearLayout.LayoutParams sendParams=new LinearLayout.LayoutParams(-2,-2);
            sendParams.leftMargin=dp(6); send.setLayoutParams(sendParams);
            root.addView(compose,params(0));
        }
        LinearLayout nav=column(true); nav.setPadding(dp(8),dp(6),dp(8),dp(8));
        String[] tabs={"Chat","World","Ideals","Models"};
        for (int i=0;i<tabs.length;i++) {
            final int destination=i;
            Button b=button(nav,tabs[i],tab==i,()->{hideKeys();show(destination);});
            b.setPadding(dp(1),dp(6),dp(1),dp(6)); b.setTextSize(14);
        }
        root.addView(nav,params(0));
        setContentView(root);
        if (tab==0 && !messages.isEmpty()) bottom();
    }
    private void bottom() { scroll.post(()->scroll.scrollTo(0,body.getHeight())); }
    private TextView bubble(String role,String value) {
        boolean user=role.equals("You");
        text(body,role,13,GREEN,true,13);
        TextView t=text(body,value,17,INK,false,4);
        t.setBackground(card(user?SOFT:WHITE)); t.setPadding(dp(13),dp(11),dp(13),dp(11));
        t.setTextIsSelectable(true); return t;
    }
    private void chat() {
        Weights w=Weights.ALL[selected];
        if (!w.ready(dir)) {
            title("What would a fairer world look like?");
            detail("Talk with a local AI. Give it your principles and let it govern three fictional countries. See whose lives improve and who loses out.");
            text(body,"Choose a model to start",19,INK,true,20);
            detail(w.label+"  ·  "+w.space()+" from Hugging Face. Use Wi-Fi and keep the app open. After setup, chat works offline.");
            button(body,downloadLabel(w),true,()->install(selected));
            button(body,"Compare model sizes",false,()->show(3));
            detail("Your messages stay on this phone. No account or paid key. You can try the world manually before downloading.");
            return;
        }
        if (messages.isEmpty()) {
            title("What’s on your mind?");
            detail("Local chat · Short memory · Replies can be wrong. Try a question or write your own.");
            for (String q:new String[]{"Do people born poor have less freedom?", "How could countries cooperate to prevent violence?", "Who should be able to overrule an AI?"})
                button(body,q,false,()->{input.setText(q);send();});
        } else {
            button(body,"Clear conversation",false,()->{messages.clear(); input.setText("");worker.execute(()->{if(ai!=null)ai.clear();});show(0);});
            for (String[] m:messages) bubble(m[0],m[1]);
        }
    }
    private void send() {
        String question=input.getText().toString().trim();
        if (question.isEmpty()) return;
        hideKeys(); input.setText("");
        messages.add(new String[]{"You",question});
        while (messages.size()>39) { messages.remove(0); messages.remove(0); }
        show(0);
        streaming=bubble("AIdealAI","…"); bottom();
        run("Reading your message…",()->{
            LocalAI current=engine();
            progress("Generating on your device…");
            String reply=current.answer(question,partial->ui(()->{
                streaming.setText(partial); bottom();
            }),this::stopped,(int)System.nanoTime());
            boolean clipped=current.clipped;
            ui(()->finishReply(reply+(clipped?"\n\n[Length limit reached]":"")));
        });
    }
    private void finishReply(String reply) {
        messages.add(new String[]{"AIdealAI",reply});
        streaming.setText(reply); streaming=null; bottom();
    }
    private void world() {
        title("Three countries");
        detail(society.status());
        detail("This is a toy world. The AI can choose a policy for one year. It has no control over real people.");
        text(body,"What should it prioritize?",16,INK,true,12);
        input=field(goal,"Goal for this year",4,320); body.addView(input,params(6));
        boolean ready=Weights.ALL[selected].ready(dir);
        button(body,ready?"Let AI govern one year":"Get a model to let AI govern",true,()->{
            if (!ready) { show(3); return; }
            hideKeys(); goal=input.getText().toString();
            run("Comparing four policies…",()->{
                LocalAI current=engine();
                String ballot=society.ballot(goal);
                int vote=current.choose(ballot,this::stopped);
                ui(()->{if(!stopped()) advance(vote,"AI chose",ballot);});
            });
        });
        button(body,"Choose a policy myself",false,()->new AlertDialog.Builder(this)
            .setTitle("Advance one fictional year").setItems(Civilization.POLICY,(d,i)->{
                goal=input.getText().toString();advance(i,"You chose",society.ballot(goal));
            }).show());
        if (!report.isEmpty()) {
            if (ready) button(body,"Discuss this with AI",false,()->{
                show(0); input.setText("Who lost out in the last simulated year? Suggest one alternative and explain the tradeoff.");
                input.setSelection(input.length());
            });
            bubble("Latest year",report);
            button(body,"See forecasts before the choice",false,()->new AlertDialog.Builder(this).setMessage(forecasts).setPositiveButton("Close",null).show());
        }
        button(body,"Reset this world",false,()->{
            society=new Civilization(42);report="";forecasts="";messages.clear();
            worker.execute(()->{if (ai!=null) ai.clear();}); show(1);
        });
        detail("Same seed on reset. The four policies split one budget across safety, education and income support. Their effects are assumptions, not real forecasts.");
        button(body,"Other research · hunger and villages",false,()->startActivity(new Intent(this, DashboardActivity.class)));
    }
    private void advance(int vote,String who,String ballot) {
        forecasts=ballot;
        report=who+" "+Civilization.POLICY[vote]+"\n"+society.enact(vote);
        show(1);
        scroll.post(()->scroll.scrollTo(0,dp(150)));
    }
    private void principles() {
        title("Your principles");
        detail("Tell the AI what to care about, where it should disagree with you and what a good decision means.");
        input=field(values,"Write your principles",14,750); body.addView(input,params(14));
        button(body,"Save on this phone",true,()->{
            String s=input.getText().toString().trim();
            if (s.isEmpty()) {status.setText("Add at least one principle.");return;}
            values=s; prefs.edit().putString("ideals",values).apply();
            messages.clear(); worker.execute(()->{if(ai!=null) ai.clear();});
            hideKeys();show(0);status.setText("Principles saved. Started a new conversation.");
        });
        button(body,"Restore starting text",false,()->input.setText(LocalAI.IDEALS));
        detail("Saving starts a new chat. This changes the model’s instructions, not its trained weights. A small model can misunderstand or ignore them. No policy can act outside the simulation.");
    }
    private String downloadLabel(Weights w) { return (w.partial(dir).length()>0?"Resume ":"Download ")+w.label+" · "+w.space(); }
    private void models() {
        title("Local models");
        detail(String.format(Locale.US,"%.1f GB system memory · %.1f GB storage free",ram/1e9,dir.getUsableSpace()/1e9));
        detail("Choose one. Larger models can be slow or run out of memory. Downloads use Hugging Face. Keep the app open on Wi-Fi.");
        String[] use={"Smallest. Can lose context.","Lightweight conversation.","Better for complex questions.","For high-memory phones."};
        for(int i=0;i<Weights.ALL.length;i++) {
            final int k=i;
            Weights w=Weights.ALL[i];
            text(body,w.label+" · "+w.space(),18,INK,true,18);
            detail(use[i]+(k==suggested?" Suggested for this phone.":""));
            boolean active=k==selected && w.ready(dir);
            button(body,active?"Selected · Open chat":w.ready(dir)?"Use this model":downloadLabel(w),k==suggested||active,()->{
                if(active) {show(0);return;}
                if(w.ready(dir)) {select(k);return;}
                if(k>suggested) new AlertDialog.Builder(this).setMessage("This may be slow or exceed available RAM. Download "+w.space()+" anyway?")
                    .setNegativeButton("Cancel",null).setPositiveButton("Download",(d,n)->install(k)).show();
                else install(k);
            });
            if (w.file(dir).exists() || w.partial(dir).exists()) button(body,"Remove "+w.label,false,()->confirmRemove(k));
        }
        detail("Qwen3 · Q4_K_M GGUF · Qwen and Unsloth · Apache 2.0. Inference by llama.cpp. Chats are held in memory. Principles and downloaded weights stay on the phone.");
    }
    private void confirmRemove(int k) {
        Weights w=Weights.ALL[k];
        new AlertDialog.Builder(this).setMessage("Remove "+w.label+" and any partial download?")
            .setNegativeButton("Cancel",null).setPositiveButton("Remove",(d,n)->run("Removing…",()->{
                if(loaded==k) unload();
                for(File f:new File[]{w.file(dir),w.partial(dir)})
                    if(f.exists()&&!f.delete()) throw new java.io.IOException("Could not remove file.");
                ui(()->{if(k==selected) messages.clear();show(3);});
            })).show();
    }
    private void select(int k) {
        if (k!=selected) { messages.clear();worker.execute(this::unload); }
        selected=k; prefs.edit().putInt("model",k).apply(); show(0);
    }
    private void install(int k) {
        run("Starting…",()->{
            Weights.ALL[k].install(dir,this::stopped,this::progress);
            ui(()->select(k));
        });
    }
    private LocalAI engine() throws java.io.IOException {
        if (loaded!=selected) {
            unload();
            Weights w=Weights.ALL[selected];
            File file=w.file(dir);
            if (!w.valid(file,this::stopped,this::progress))
                throw new java.io.IOException("Weights changed. Remove and download this model again.");
            progress("Loading "+w.label+"…");
            ai=new LocalAI(file,Math.min(4,Runtime.getRuntime().availableProcessors()));
            loaded=selected;
        }
        ai.ideals=values; ai.world=report;
        return ai;
    }
    private void unload() { if(ai!=null) ai.close();ai=null;loaded=-1; }
    private boolean stopped() { return gone||cancelled; }
    private void ui(Runnable work) { runOnUiThread(()->{if(!gone) work.run();}); }
    private void progress(String message) { ui(()->{ if(!cancelled)status.setText(message); }); }
    interface Task { void execute() throws Exception; }
    private void run(String label,Task task) {
        if(busy) return;
        busy=true;cancelled=false;
        stop.setVisibility(View.VISIBLE);stop.setEnabled(true);status.setText(label);
        if(input!=null) input.setEnabled(false);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        worker.execute(()->{
            String failure="";
            try {task.execute();}
            catch (CancellationException e) {failure="Stopped.";}
            catch (Exception | LinkageError e) {failure="Could not finish. "+e.getMessage();}
            final String note=failure;
            ui(()->{
                busy=false;stop.setVisibility(View.GONE);
                if(input!=null)input.setEnabled(true);
                if (!note.isEmpty() && streaming!=null) {
                    String partial=streaming.getText().toString();
                    finishReply((partial.equals("…")?"":partial+"\n")+note);
                    status.setText("");
                } else status.setText(note);
                getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            });
        });
    }
    @Override protected void onDestroy() {
        gone=true;
        worker.execute(this::unload);worker.shutdown();
        super.onDestroy();
    }
    static void fitSystemBars(View root) {
        root.setOnApplyWindowInsetsListener((view,insets)->{
            Insets edge=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout()|WindowInsets.Type.ime());
            view.setPadding(edge.left,edge.top,edge.right,edge.bottom);
            return WindowInsets.CONSUMED;
        });
    }
}

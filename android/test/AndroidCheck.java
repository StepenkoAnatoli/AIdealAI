package io.github.stepenkoanatoli.aidealai;

import android.app.AlertDialog;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.SharedPreferences;
import android.os.Looper;
import android.view.*;
import android.widget.*;
import java.io.File;
import java.nio.file.Files;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.*;
import org.robolectric.annotation.*;
import org.robolectric.shadows.ShadowAlertDialog;
import static org.junit.Assert.*;

/** Android 13, JUnit 4, host build of the app's JNI library. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk=33,manifest=Config.NONE,qualifiers="w360dp-h760dp-xhdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
public class AndroidCheck {
    MainActivity app;
    @Test public void libraryWithoutModel() throws Exception {
        var controller=Robolectric.buildActivity(MainActivity.class).setup();
        app=controller.get();idle();
        var index=MainActivity.class.getDeclaredField("library");index.setAccessible(true);
        Knowledge data=new Knowledge(new java.io.FileInputStream("build/lessons.bin"));
        index.set(app,data);
        press("Open library");assertNotNull(find("Evidence lab  ·  נתונים"));press("More lessons");press("Previous lessons");
        field().setText("אבטלה");press("Search");
        assertNotNull(find("Unemployment"));
        capture("library",360,800);
        press("Unemployment");press("Next section");press("Previous section");press("Back to library");
        field().setText("כמה זה 7 כפול 9?");press("Search");assertNotNull(find("7 × 9 = 63"));
        field().setText("Translate good night into Hebrew.");press("Search");assertNotNull(find("לילה טוב"));
        press("Back to chat");assertNotNull(find("Explore without a model"));
        controller.pause().stop().destroy();
    }
    @Test public void recallAcrossSavedChats(){
        var c=Robolectric.buildActivity(MainActivity.class).setup();app=c.get();idle();
        Chats chats=new Chats(settings());chats.saved=true;
        chats.add(new Chats.Turn("My city is Haifa.","My city is Acre.","fixture",true));
        chats.fresh();
        assertNull(chats.recall("Where do I live?",chats.current.context()).answer);
        chats.recallHistory=true;chats.store();chats=new Chats(settings());
        assertEquals("Haifa",chats.recall("איפה אני גר?",chats.current.context()).answer);
        chats.add(new Chats.Turn("I live in Nazareth.","OK","fixture",true));
        chats.fresh();
        assertEquals("Conflicting chats",chats.recall("Where do I live?",chats.current.context()).source);
        chats.forget(chats.list.get(0));
        assertEquals("Haifa",chats.recall("Where do I live?",chats.current.context()).answer);
        chats.memory.save(Memory.parse("My city is Eilat",true));
        assertEquals("Eilat",chats.recall("Where do I live?",chats.current.context()).answer);
        assertEquals("Memory conflict",chats.recall("Where do I live?",java.util.Collections.singletonList(new String[]{"I moved to Prague",""})).source);
        chats.memory.saved.clear();chats.saved=false;chats.store();
        assertFalse(chats.recallHistory);
        assertNull(chats.recall("Where do I live?",chats.current.context()).answer);
        c.pause().stop().destroy();
    }
    View find(View v,String key) {
        if(key.equals(v.getContentDescription()) || (key.equals("@input") && v instanceof EditText)
            || (v instanceof TextView && key.equals(((TextView)v).getText().toString()))) return v;
        if(v instanceof ViewGroup) {
            ViewGroup group=(ViewGroup)v;
            for(int i=0;i<group.getChildCount();i++){
                View answer=find(group.getChildAt(i),key);
                if(answer!=null)return answer;
            }
        }
        return null;
    }
    View find(String key){return find(app.getWindow().getDecorView(),key);}
    EditText field(){return (EditText)find("@input");}
    void press(String key){
        View v=find(key);assertNotNull("Missing "+key,v);
        while(!v.isClickable() && v.getParent() instanceof View)v=(View)v.getParent();
        assertTrue(key,v.performClick());idle();
    }
    void idle(){ Shadows.shadowOf(Looper.getMainLooper()).idle(); }
    void confirm(){
        AlertDialog dialog=ShadowAlertDialog.getLatestAlertDialog();
        assertTrue(dialog.isShowing());dialog.getButton(AlertDialog.BUTTON_POSITIVE).performClick();idle();
    }
    void finishJob() throws Exception {
        for(int i=0;i<2400;i++){
            Thread.sleep(100);idle();
            if(!find("Stop").isShown())return;
        }
        fail("Worker timeout");
    }
    SharedPreferences settings(){return app.getSharedPreferences("settings",Context.MODE_PRIVATE);}
    @Test public void noModel() {
        var controller=Robolectric.buildActivity(MainActivity.class).setup();
        app=controller.get();idle();
        assertNotNull(find("Start with a local AI"));
        press("Dark theme");assertTrue(settings().getBoolean("night",false));
        press("Light theme");press("Models");assertNotNull(find("Qwen3 8B"));
        press("Chat");press("Explore without a model");assertNull(find("Let AI choose"));
        press("Change scenario");press("Start River valley");
        press("Choose a policy myself");press("Joint safety pact");assertNotNull(find("Year 1"));
        assertNotNull(find("Independent countries had 20 fewer people in poverty."));
        press("Harm incidents");assertNotNull(find("The selected policy matched the lowest count this year."));
        press("View forecast and countries");assertNotNull(find("97 / 100"));assertNotNull(find("14"));
        press("Back to results");press("Choose a policy myself");press("One federation");
        assertNotNull(find("Year 2"));press("Undo last year");assertNotNull(find("You chose Joint safety pact"));
        press("Reset world");confirm();assertNotNull(find("Year 0"));
        press("Ideals");press("Challenge my assumptions.");assertTrue(field().getText().toString().endsWith("Challenge my assumptions."));
        press("Save principles");assertTrue(settings().getString("ideals","").endsWith("Challenge my assumptions."));
        controller.pause().stop().destroy();
    }
    @Test public void connectedWorld() throws Exception {
        var controller=Robolectric.buildActivity(MainActivity.class).setup();app=controller.get();idle();
        press("World");assertNotNull(find(Civilization.DESCRIPTIONS[7]));capture("families",360,800);
        press("Run 25 years");ShadowAlertDialog.getLatestAlertDialog().getListView().performItemClick(null,1,1);idle();finishJob();
        assertNotNull(find("Year 25"));assertNotNull(find("Years 1–25"));capture("generation25",360,800);
        press("Year by year");assertNotNull(find("YEAR 1"));press("Back to results");
        press("Undo last year");assertNotNull(find("Year 24"));press("Reset world");confirm();
        press("Change scenario");press("Start Trading coast");capture("coast",360,800);
        field().setText("Reduce poverty");press("Read goal offline");finishJob();
        assertNotNull(find("OFFLINE WORD MATCH"));assertNotNull(find("Interpreted as Poverty"));
        press("Back without changes");assertNotNull(find("Year 0"));
        press("Change scenario");press("Change seed  ·  42");press("Start Dry frontier");
        press("Compare five years");finishJob();assertNotNull(find("Goal  ·  Balance"));
        press("Choose another policy");press("One federation");
        assertNotNull(find("Year 1"));press("Hungry");assertNotNull(find("People going hungry"));
        press("Mean skill");assertNotNull(find("Average skill (%)"));capture("trends",360,800);
        press("View forecast and countries");assertNotNull(find("Mean skill (%)"));capture("detail",320,660);
        press("Back to results");press("Undo last year");
        assertNotNull(find(Civilization.DESCRIPTIONS[4]));
        press("Change scenario");assertNotNull(find("Change seed  ·  43"));
        press("Food trade  ·  65%");press("Food trade  ·  100%");press("Clinic share  ·  50%");
        press("Start Rent squeeze");press("Choose a policy myself");press("One federation");
        press("Missed care");assertNotNull(find("Residents who missed care"));
        press("Behind on bills");assertNotNull(find("Residents behind on bills"));
        capture("rents",360,800);press("View forecast and countries");assertNotNull(find("Persistent poverty"));
        press("Back to results");press("Undo last year");
        assertNotNull(find("Food trade 0%   ·   Clinics 80% of safety funds"));
        press("Change scenario");
        press("Start Clinic surge");press("Choose a policy myself");press("Education compact");
        press("Reset world");confirm();assertNotNull(find(Civilization.DESCRIPTIONS[5]));
        controller.pause().stop().destroy();
    }
    @Test public void memoryAcrossRestarts() throws Exception {
        var first=Robolectric.buildActivity(MainActivity.class).setup();app=first.get();idle();
        press("Chat history");press("Saved memories");field().setText("My project is Copper");
        press("Review memory");confirm();
        assertNotNull(find("Copper"));assertFalse(settings().contains("threads"));
        field().setText("My pet is Milo");press("Review memory");
        ShadowAlertDialog.getLatestAlertDialog().getButton(AlertDialog.BUTTON_NEGATIVE).performClick();idle();
        assertNull(find("Milo"));assertEquals(1,new Chats(settings()).memory.saved.size());
        press("Edit project");field().setText("Project = Northwind");press("Review memory");confirm();
        assertNull(find("Copper"));assertNotNull(find("Northwind"));capture("memory",360,800);
        first.pause().stop().destroy();
        var second=Robolectric.buildActivity(MainActivity.class).setup();app=second.get();idle();
        Weights w=Weights.ALL[0];
        try(java.io.RandomAccessFile f=new java.io.RandomAccessFile(w.file(app.getFilesDir()),"rw")){f.setLength(w.size);}
        press("Models");press("Chat");field().setText("What is my project?");press("Send");
        assertNotNull(find("Saved memory"));assertNotNull(find("Northwind"));
        press("New chat");field().setText("Remember my name is Ella");press("Send");confirm();
        field().setText("What is my name?");press("Send");assertNotNull(find("Ella"));
        press("Chat history");press("Saved memories");press("Forget project");confirm();
        assertNull(find("Northwind"));assertNotNull(find("Ella"));
        press("Forget all memories");confirm();assertFalse(settings().contains("personalNotes"));
        second.pause().stop().destroy();
    }
    @Test public void upgradeAndRecallOldTurn() throws Exception {
        var c=Robolectric.buildActivity(MainActivity.class).setup();app=c.get();idle();
        org.json.JSONArray thread=new org.json.JSONArray().put("");
        for(int n=0;n<20;n++)thread.put(new org.json.JSONArray()
            .put(n==0?"Our dog is named Penny.":"Question "+n)
            .put("Old reply "+n).put("Qwen3 0.6B").put(true));
        settings().edit().putBoolean("saveChats",true).putString("threads",new org.json.JSONArray().put(thread).toString()).apply();
        Weights w=Weights.ALL[0];
        try(java.io.RandomAccessFile f=new java.io.RandomAccessFile(w.file(app.getFilesDir()),"rw")){f.setLength(w.size);}
        c.pause().stop().destroy();
        var launched=Robolectric.buildActivity(MainActivity.class).setup();app=launched.get();idle();
        press("Chat history");press("Our dog is named Penny.");
        field().setText("What did I call my dog?");press("Send");
        assertNotNull(find("Penny"));assertNotNull(find("This chat"));
        assertEquals(21,new Chats(settings()).list.get(0).turns.size());
        assertFalse(settings().contains("personalNotes"));launched.pause().stop().destroy();
    }
    @Test public void limitsAndPersistence(){
        var controller=Robolectric.buildActivity(MainActivity.class).setup();app=controller.get();
        Chats chats=new Chats(settings());
        for(int i=0;i<17;i++){
            chats.fresh();chats.current.world="World "+i;
            for(int j=0;j<50;j++)chats.add(new Chats.Turn("q"+j,"a"+j,"fixture",j!=49));
        }
        assertFalse(settings().contains("threads"));assertEquals(16,chats.list.size());
        chats.saved=true;chats.store();
        Chats restored=new Chats(settings());
        Chats.Thread latest=restored.list.get(0);
        assertEquals("World 16",latest.world);assertEquals(48,latest.turns.size());
        assertEquals("q2",latest.title());assertEquals(47,latest.context().size());
        restored.forget(latest);assertEquals(15,new Chats(settings()).list.size());
        restored.saved=false;restored.store();assertFalse(settings().contains("threads"));
        controller.pause().stop().destroy();
    }
    @Test public void modelSwitchAndRestart() throws Exception {
        var c=Robolectric.buildActivity(MainActivity.class).setup();
        app=c.get();idle();
        // Sparse size-only fixtures exercise navigation, never inference.
        for(int i=0;i<2;i++){
            Weights w=Weights.ALL[i];
            try(java.io.RandomAccessFile f=new java.io.RandomAccessFile(w.file(app.getFilesDir()),"rw")){
                f.setLength(w.size);
            }
        }
        press("Models");
        int first=settings().getInt("model",0)==1?0:1;
        if(find("Open chat  ·  1.11 GB")!=null)first=0;
        press("Use model  ·  "+Weights.ALL[first].space());
        assertNotNull(find("Switch model, "+Weights.ALL[first].label));
        press("Models");press("Use model  ·  "+Weights.ALL[1-first].space());
        c.pause().stop().destroy();
        var next=Robolectric.buildActivity(MainActivity.class).setup();
        app=next.get();idle();
        assertNotNull(find("Switch model, "+Weights.ALL[1-first].label));
        field().setText("Draft");
        capture("compact-chat",320,290);
        assertTrue(field().isShown());assertTrue(find("Send").isShown());
        next.pause().stop().destroy();
    }
    @Test public void chatAndVote() throws Exception {
        var controller=Robolectric.buildActivity(MainActivity.class).setup();app=controller.get();idle();
        Weights w=Weights.ALL[0];
        Files.createSymbolicLink(w.file(app.getFilesDir()).toPath(),new File(System.getProperty("weights"),w.name).toPath());
        press("Models");press("Chat adapter  ·  On");press("Chat");press("Models");
        press("Chat adapter  ·  Off");press("Version  ·  0.007 stable");assertTrue(settings().getBoolean("trial8",false));
        press("Version  ·  0.008 trial");press("Chat");
        field().setText("Draft");press("World");press("Chat");
        assertEquals("Draft",field().getText().toString());field().setText("");
        String prompt="Do people born poor have less freedom?";
        press(prompt);finishJob();assertNotNull(find("Qwen3 0.6B · Tuned"));
        assertNotNull(find("Regenerate reply"));press("Copy reply");
        String reply=app.getSystemService(ClipboardManager.class).getPrimaryClip().getItemAt(0).getText().toString();
        assertFalse(reply.isEmpty());assertFalse(reply,reply.contains("Could not finish"));
        press("Regenerate reply");press("Stop");finishJob();
        assertNotNull("Stopping a retry must preserve the previous reply",find("Copy reply"));
        press("Chat history");assertFalse(settings().contains("threads"));
        press("Save on this phone");assertTrue(settings().contains("threads"));
        press("New chat");assertNull(find("Copy reply"));press("Chat history");press(prompt);
        assertNotNull(find("Copy reply"));
        press("World");field().setText("Reduce hunger");
        press("Interpret my goal");finishJob();assertNotNull(find("Interpreted as Hunger"));
        capture("outlook",360,800);
        press("Goal  ·  Hunger");
        ShadowAlertDialog.getLatestAlertDialog().getListView().performItemClick(null,5,5);idle();
        assertNotNull(find("Goal  ·  Health"));
        press("Back without changes");assertNotNull(find("Year 0"));assertEquals("Reduce hunger",field().getText().toString());
        field().setText("Reduce hunger");press("Interpret my goal");finishJob();
        Outlook projected=new Outlook(new Civilization(42,7));
        press("Run one year  ·  "+Civilization.POLICY[projected.best(3)]);
        assertNotNull(find("Year 1"));press("Undo last year");
        press("Change scenario");press("Start River valley");
        assertNotNull(find("Check the choice yourself"));press("Let AI choose");finishJob();assertNotNull(find("Year 1"));
        press("Discuss this year");assertTrue(field().getText().toString().contains("Who lost out in year 1?"));
        field().setText("Which policy did we choose?");press("Send");
        assertNotNull(find("World record"));
        assertNotNull(find("Year 1 · Independent countries"));
        press("Chat history");assertEquals(2,new Chats(settings()).list.size());
        press("Delete chat");confirm();assertEquals(1,new Chats(settings()).list.size());
        press("Delete chat");confirm();assertTrue(new Chats(settings()).list.isEmpty());
        press("Save on this phone");confirm();assertFalse(settings().contains("threads"));
        controller.pause().stop().destroy();
    }
    private void capture(String name,int w,int h) throws Exception {
        View v=app.findViewById(android.R.id.content);
        int width=app.dp(w), height=app.dp(h);
        v.measure(View.MeasureSpec.makeMeasureSpec(width,View.MeasureSpec.EXACTLY),
                  View.MeasureSpec.makeMeasureSpec(height,View.MeasureSpec.EXACTLY));
        v.layout(0,0,width,height);
        if(h>=315)assertTrue(find("Models").isShown());
        if(System.getProperty("screens")!=null){
            android.graphics.Bitmap b=android.graphics.Bitmap.createBitmap(width,height,android.graphics.Bitmap.Config.ARGB_8888);
            v.draw(new android.graphics.Canvas(b));
            try(java.io.FileOutputStream f=new java.io.FileOutputStream(new File(System.getProperty("screens"),name+".png"))){
                b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,f);
            }
        }
    }
    @Test public void layoutsAndScenarios() throws Exception {
        var controller=Robolectric.buildActivity(MainActivity.class).setup();
        app=controller.get();idle();
        capture("home",360,800);
        press("Compare models");capture("guide",320,640);
        assertNotNull(find("Olmo 3 7B"));assertNotNull(find("12 / 16"));
        press("Choose a model");press("Chat");press("Explore without a model");
        press("Change scenario");press("Start Early industry");
        press("Choose a policy myself");press("Education compact");
        capture("results",360,800);
        press("Year by year");assertNotNull(find("You chose Education compact"));
        press("Back to results");press("Undo last year");
        assertNotNull(find(Civilization.DESCRIPTIONS[1]));
        press("Change scenario");press("Start Open schools");press("Dark theme");
        capture("schools",412,856);
        press("Models");
        Weights w=Weights.ALL[0];
        try(java.io.RandomAccessFile f=new java.io.RandomAccessFile(w.partial(app.getFilesDir()),"rw")){
            f.setLength(w.size/2);
        }
        press("World");press("Models");assertNotNull(find("50% saved on this phone"));
        press("Remove Qwen3 0.6B");confirm();finishJob();assertFalse(w.partial(app.getFilesDir()).exists());
        controller.pause().stop().destroy();
    }
    @Test @Config(qualifiers="he-rIL-ldrtl-w320dp-h620dp-xhdpi")
    public void rtlLargeText() throws Exception {
        RuntimeEnvironment.setFontScale(1.5f);
        var controller=Robolectric.buildActivity(MainActivity.class).setup();
        app=controller.get();idle();
        app.findViewById(android.R.id.content).setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        press("Ideals");field().setText("שלום לכולם");capture("rtl",320,620);
        press("Save principles");assertEquals("שלום לכולם",settings().getString("ideals",""));
        press("World");capture("wide",740,360);
        press("Choose a policy myself");press("One federation");assertNotNull(find("Year 1"));
        controller.pause().stop().destroy();
    }
}

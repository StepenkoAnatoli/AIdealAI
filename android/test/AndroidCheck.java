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
        for(int i=0;i<1200;i++){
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
    @Test public void limitsAndPersistence(){
        var controller=Robolectric.buildActivity(MainActivity.class).setup();app=controller.get();
        Chats chats=new Chats(settings());
        for(int i=0;i<13;i++){
            chats.fresh();chats.current.world="World "+i;
            for(int j=0;j<22;j++)chats.add(new Chats.Turn("q"+j,"a"+j,"fixture",j!=21));
        }
        assertFalse(settings().contains("threads"));assertEquals(12,chats.list.size());
        chats.saved=true;chats.store();
        Chats restored=new Chats(settings());
        Chats.Thread latest=restored.list.get(0);
        assertEquals("World 12",latest.world);assertEquals(20,latest.turns.size());
        assertEquals("q2",latest.title());assertEquals(19,latest.context().size());
        restored.forget(latest);assertEquals(11,new Chats(settings()).list.size());
        restored.saved=false;restored.store();assertFalse(settings().contains("threads"));
        controller.pause().stop().destroy();
    }
    @Test public void chatAndVote() throws Exception {
        var controller=Robolectric.buildActivity(MainActivity.class).setup();app=controller.get();idle();
        Weights w=Weights.ALL[0];
        Files.createSymbolicLink(w.file(app.getFilesDir()).toPath(),new File(System.getProperty("weights"),w.name).toPath());
        press("Models");press("Chat");
        field().setText("Draft");press("World");press("Chat");
        assertEquals("Draft",field().getText().toString());field().setText("");
        String prompt="Do people born poor have less freedom?";
        press(prompt);finishJob();
        assertNotNull(find("Regenerate reply"));press("Copy reply");
        String reply=app.getSystemService(ClipboardManager.class).getPrimaryClip().getItemAt(0).getText().toString();
        assertFalse(reply.isEmpty());assertFalse(reply,reply.contains("Could not finish"));
        press("Regenerate reply");press("Stop");finishJob();
        assertNotNull("Stopping a retry must preserve the previous reply",find("Copy reply"));
        press("Chat history");assertFalse(settings().contains("threads"));
        press("Save on this phone");assertTrue(settings().contains("threads"));
        press("New chat");assertNull(find("Copy reply"));press("Chat history");press(prompt);
        assertNotNull(find("Copy reply"));
        press("World");press("Let AI choose");finishJob();assertNotNull(find("Year 1"));
        press("Discuss this year");assertTrue(field().getText().toString().contains("Who lost out in year 1?"));
        press("Chat history");press("Delete chat");confirm();assertTrue(new Chats(settings()).list.isEmpty());
        press("Save on this phone");confirm();assertFalse(settings().contains("threads"));
        controller.pause().stop().destroy();
    }
}

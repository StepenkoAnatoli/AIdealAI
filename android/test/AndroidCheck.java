package io.github.stepenkoanatoli.aidealai;
import android.view.*;
import android.widget.*;
import android.os.Looper;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.*;
import org.robolectric.annotation.*;
import java.io.File;
import java.nio.file.Files;
import static org.junit.Assert.*;

@RunWith(RobolectricTestRunner.class)
@Config(sdk=33,manifest=Config.NONE)
public class AndroidCheck {
 MainActivity app;
 View find(View v,String title){
  if (title.equals("Chat") && v instanceof Button && ((Button)v).getText().toString().equals(title)) return v;
  if (!title.equals("Chat") && v instanceof TextView && ((TextView)v).getText().toString().contains(title)) return v;
  if (v instanceof ViewGroup) for (int i=0; i<((ViewGroup)v).getChildCount();i++) {
    View answer=find(((ViewGroup)v).getChildAt(i),title);
    if(answer!=null) return answer;
  }
  return null;
 }
 View find(String s) { return find(app.getWindow().getDecorView(),s); }
 void press(String s) {
  View v=find(s); assertNotNull(s,v); assertTrue(s,v.performClick()); idle();
 }
 void idle(){ Shadows.shadowOf(Looper.getMainLooper()).idle(); }
 void finishJob() throws Exception {
  for(int i=0;i<1200;i++){
   Thread.sleep(100);idle();View stop=find("Stop");
   if (stop==null || stop.getVisibility()==View.GONE) return;
  }
  fail("Worker timeout");
 }
 @Test public void phone() throws Exception {
  var controller=Robolectric.buildActivity(MainActivity.class).setup();
  app=controller.get(); idle();
  assertNotNull(find("fairer world"));
  press("Ideals"); assertNotNull(find("equal worth")); press("Save on this phone");
  press("World"); assertNotNull(find("three countries"));
  press("Models"); assertNotNull(find("Qwen3 8B"));
  System.out.println("Startup, principles, world, model choices OK");
  Weights w=Weights.ALL[0];
  Files.createSymbolicLink(w.file(app.getFilesDir()).toPath(), new File(System.getProperty("weights"),w.name).toPath());
  press("Chat"); if (find("Compare model sizes")!=null) {press("Compare model sizes");press("Use this model");}
  press("Do people born poor");finishJob();
  assertNull(find("Could not finish")); assertNotNull(find("Clear conversation"));
  System.out.println("Chat using native engine OK");
  press("World");press("Let AI govern one year");finishJob();
  assertNotNull(find("AI chose")); assertNotNull(find("Year 1"));
  press("Discuss this with AI");assertNotNull(find("Who lost out"));press("Clear conversation");
  press("World");press("Reset this world");assertNotNull(find("Year 0"));
  System.out.println("Model vote, world step, discuss, reset OK");
  controller.pause().stop().destroy();
 }
}

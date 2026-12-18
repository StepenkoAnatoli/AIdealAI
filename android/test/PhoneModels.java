package io.github.stepenkoanatoli.aidealai;

import java.io.File;
import java.util.concurrent.CancellationException;

/** Optional CPU check. Takes a directory containing the four approved files. */
public class PhoneModels {
    public static void main(String[] args) throws Exception {
        for(Weights w:Weights.ALL){
            File file=w.file(new File(args[0]));
            if(!w.valid(file,()->false,x->{}))throw new AssertionError("Missing or changed "+w.name);
            try(LocalAI model=new LocalAI(file,4)){
                if(w==Weights.ALL[0]){
                    try{
                        model.goalInput("Education",()->true);
                        throw new AssertionError("Missed stop");
                    } catch(CancellationException expected){}
                    int id=GoalAdapter.best(GoalAdapter.scores(model.goalInput("Reduce hunger",()->false)));
                    if(id!=3)throw new AssertionError("Expected hunger");
                }
                Civilization world=new Civilization(73,4);
                int policy=model.choose(world.ballot("Reduce hunger."),()->false);
                if(policy<0||policy>=4)throw new AssertionError("Bad vote");
                model.world=world.enact(policy);
                String reply=model.answer("Just give the name of the chosen policy.",x->{},()->false,42);
                if(reply.trim().isEmpty())throw new AssertionError("Empty reply");
                System.out.println(w.label+" | "+Civilization.POLICY[policy]+" | "+reply.replace('\n',' '));
            }
        }
    }
}

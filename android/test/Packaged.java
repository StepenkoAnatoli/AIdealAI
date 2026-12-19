package io.github.stepenkoanatoli.aidealai;
import java.util.*;
import java.util.zip.*;
public class Packaged {
 public static void main(String[] args)throws Exception {
    try (ZipFile z=new ZipFile(args[0])) {
        Knowledge k=new Knowledge(z.getInputStream(z.getEntry("assets/lessons.bin")));
        int first=0,any=0;
        for (String id:k.lessons.keySet()) {
            Knowledge.Section s=k.lessons.get(id).get(0);
            List<Knowledge.Section> v=k.search(s.lesson);
            if(!v.isEmpty() && v.get(0).id.equals(id)) first++;
            if(v.stream().anyMatch(r->r.id.equals(id)))any++;
            if(v.size()>10 || v.stream().map(r->r.id).distinct().count()!=v.size())throw new AssertionError();
        }
        System.out.println(k.lessons.size()+" lesson titles, first "+first+", top ten "+any);
        if(k.lessons.size()!=188 || first<170 || any!=188)throw new AssertionError("Lesson titles");
        for (String q:new String[]{"אבטלה","אַבְטָלָה","האבטלה","מַחְשֵׁב","עוני","בינה מלאכותית"})System.out.println(q+" "+k.search(q).get(0).lesson);
        Random random=new Random(640);
        for(int i=0;i<10000;i++){
            int balance=random.nextInt(2000),cost=random.nextInt(balance+1),price=random.nextInt(2000),left=balance-cost-price;
            String result=Reasoning.answer("I spent "+cost+" of my "+balance+" coins. Can I afford an item costing "+price+"?");
            if(!result.endsWith(left<0?"No. You need "+(-left)+" more.":"Yes. You would have "+left+" left."))throw new AssertionError(result);
        }
        System.out.println("10000 budget tests passed");
    }
 }
}

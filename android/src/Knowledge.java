package io.github.stepenkoanatoli.aidealai;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.*;

/** Search the bundled lessons. Keep example numbers out of the model prompt. */
final class Knowledge {
    static final class Section {
        final String id,subject,lesson,title,body,sources;
        final float[] vector;
        Section(DataInputStream in,int dims)throws IOException{
            id=read(in);subject=read(in).replace('-',' ');lesson=read(in);
            title=read(in);body=read(in);sources=read(in);vector=vector(in,dims);
        }
    }
    final Map<String,List<String>> related=new HashMap<>();
    final List<Section> sections=new ArrayList<>();
    final Map<String,List<Section>> lessons=new LinkedHashMap<>();
    private static String read(DataInputStream in)throws IOException{
        int n=in.readInt();
        if(n<0||n>1000000)throw new IOException("Invalid index");
        byte[] buf=new byte[n];in.readFully(buf);return new String(buf,StandardCharsets.UTF_8);
    }
    private static float[] vector(DataInputStream in,int n)throws IOException{
        float[] v=new float[n];for(int i=0;i<n;i++)v[i]=in.readFloat();return v;
    }
    private static final class Term {
        final int[] ids;
        final float[] scores,projection;
        final float idf;
        Term(DataInputStream in,int d)throws IOException{
            int n=in.readInt();ids=new int[n];scores=new float[n];
            for(int i=0;i<n;i++){ids[i]=in.readInt();scores[i]=in.readFloat();}
            idf=in.readFloat();projection=idf>0?vector(in,d):null;
        }
    }
    private final int dims;
    private final Map<String,Term> index=new HashMap<>();
    private final Set<String> stop;
    Knowledge(InputStream stream)throws IOException{
        try(DataInputStream in=new DataInputStream(new BufferedInputStream(stream,65536))){
            if(in.readInt()!=8)throw new IOException("Wrong lesson version");
            dims=in.readInt();int size=in.readInt();
            for(int i=0;i<size;i++){
                Section s=new Section(in,dims);
                sections.add(s);lessons.computeIfAbsent(s.id,k->new ArrayList<>()).add(s);
            }
            stop=new HashSet<>(Arrays.asList(read(in).split(" ")));
            int n=in.readInt();
            for(int i=0;i<n;i++)index.put(read(in),new Term(in,dims));
            for(String id:lessons.keySet()){
                List<String> links=Arrays.asList(read(in),read(in));
                if(links.contains(id)||!lessons.keySet().containsAll(links)||links.get(0).equals(links.get(1)))
                    throw new IOException("Invalid lesson links");
                related.put(id,links);
            }
            if(in.read()!=-1)throw new IOException("Trailing data");
        }
    }
    private static final Map<String,String> HE=new HashMap<>();
    static {
        for(String pair:("עוני poverty|עבודה employment|אבטלה unemployment|אינפלציה inflation|כלכלה economics|כסף money|שוק market|"+
            "מחירים prices|מחיר price|ביקוש demand|היצע supply|ריבית interest|מסחר trade|היסטוריה history|רומא rome|"+
            "מתמטיקה mathematics|משוואה equation|שברים fractions|אחוזים percentages|אחוז percentage|ממוצע mean|סטטיסטיקה statistics|"+
            "הסתברות probability|אלגברה algebra|גאומטריה geometry|פיזיקה physics|אור light|אנרגיה energy|חשמל electricity|"+
            "חלל universe|כוכבים stars|כבידה gravity|אסטרונומיה astronomy|תאים cells|תא cell|ביולוגיה biology|כימיה chemistry|"+
            "אטום atom|אטומים atoms|גנטיקה genetics|מחשב computer|תכנות programming|אלגוריתם algorithm|אלגוריתמים algorithms|"+
            "מיון sorting|בינה artificial|מלאכותית intelligence|למידה learning|מכונה machine|מודל model|שפה language|"+
            "רשתות networks|נתונים data|בנייה building|מדע science|אימון training|זיכרון memory|פסיכולוגיה psychology|"+
            "פילוסופיה philosophy|מוסר ethics|הומור humor|מוח brain|ילדים children|בריאות health").split("\\|")){
            String[] p=pair.split(" ");HE.put(p[0],p[1]);
        }
    }
    private String stem(String w){
        if(w.startsWith("ה")&&!HE.containsKey(w)&&HE.containsKey(w.substring(1)))w=w.substring(1);
        w=HE.getOrDefault(w,w);
        if(w.length()>4&&w.endsWith("ies"))return w.substring(0,w.length()-3)+"y";
        if(w.length()>4&&w.matches(".*(sses|xes|ches|shes|zzes)"))return w.substring(0,w.length()-2);
        if(w.length()>3&&w.endsWith("s")&&!w.matches(".*(ss|us|is)"))return w.substring(0,w.length()-1);
        return w;
    }
    private static Integer[] rank(double[] scores){
        Integer[] order=new Integer[scores.length];for(int i=0;i<order.length;i++)order[i]=i;
        Arrays.sort(order,(a,b)->Double.compare(scores[b],scores[a]));return order;
    }
    private void fuse(double[] scores,double[] total){
        Integer[] order=rank(scores);
        for(int i=0;i<order.length;i++)if(scores[order[i]]>0)total[order[i]]+=1./(61+i);
    }
    List<Section> search(String question){
        int n=sections.size();
        double[] bm=new double[n],sim=new double[n],total=new double[n],q=new double[dims];
        Map<Term,Integer> terms=new HashMap<>();
        String norm=Normalizer.normalize(question.toLowerCase(Locale.ROOT),Normalizer.Form.NFKD).replaceAll("\\p{M}","");
        for(String w:norm.split("[^a-z0-9א-ת]+")){
            if(w.length()<2||stop.contains(w))continue;
            Term t=index.get(stem(w));
            if(t!=null)terms.put(t,terms.getOrDefault(t,0)+1);
        }
        if(terms.isEmpty())return Collections.emptyList();
        for(Map.Entry<Term,Integer> e:terms.entrySet()){
            Term t=e.getKey();int f=e.getValue();
            for(int i=0;i<t.ids.length;i++)bm[t.ids[i]]+=f*t.scores[i];
            if(t.projection!=null)for(int j=0;j<dims;j++)q[j]+=t.projection[j]*(1+Math.log(f))*t.idf;
        }
        for(int i=0;i<n;i++){
            float[] v=sections.get(i).vector;
            for(int j=0;j<dims;j++)sim[i]+=v[j]*q[j];
        }
        fuse(bm,total);fuse(sim,total);
        Set<String> seen=new HashSet<>();List<Section> out=new ArrayList<>();
        for(int i:rank(total)){
            if(total[i]<=0||out.size()==10)break;
            Section s=sections.get(i);if(seen.add(s.id))out.add(s);
        }
        return out;
    }
}

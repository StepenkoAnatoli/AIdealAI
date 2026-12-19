package io.github.stepenkoanatoli.aidealai;

import java.nio.file.*;
import java.util.*;
import java.security.MessageDigest;

public class AdapterChecks {
    static void require(boolean pass) { if(!pass)throw new AssertionError(); }
    public static void main(String[] args)throws Exception{
        byte[] data=Base64.getDecoder().decode(String.join("",GoalWeights.DATA));
        StringBuilder digest=new StringBuilder();
        for(byte b:MessageDigest.getInstance("SHA-256").digest(data))digest.append(String.format("%02x",b));
        require(digest.toString().equals("04a85f4979b35d80ff592789f30cc355a487cd6b11ede8809370fd2f1de9192e"));
        var packed=ChatWeights.class.getDeclaredField("DATA");
        packed.setAccessible(true);
        byte[] chat=Base64.getDecoder().decode((String)packed.get(null));
        require(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(chat)).equals("709bccf83c31ccd3e0e65d8ede147fbba46acf9e21bcd2aa30dba46c64faf0bc"));
        require(ChatWeights.IDS.length==2107&&ChatWeights.W.length==8*(1025+2107));
        require(ChatWeights.SCALE>0&&ChatWeights.SCALE<=1);
        for(float value:ChatWeights.W)require(Float.isFinite(value));
        for(int i=1;i<ChatWeights.IDS.length;i++) require(ChatWeights.IDS[i]>ChatWeights.IDS[i-1]);
        var trial=TrialWeights.class.getDeclaredField("DATA");
        trial.setAccessible(true);
        byte[] trialChat=Base64.getDecoder().decode((String)trial.get(null));
        require(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(trialChat)).equals("4085242316ea13ff13000b72b5bb33d5732991a0da7630b5c04b9eb9489c1439"));
        require(TrialWeights.IDS.length==2667&&TrialWeights.W.length==8*(1025+2667));
        for(float value:TrialWeights.W)require(Float.isFinite(value));
        float[] row=new float[1032];
        double[] bias=GoalAdapter.scores(row);
        for(int i=0;i<8;i++){
            row[i]=10000;
            double[] logits=GoalAdapter.scores(row);
            require(GoalAdapter.best(logits)==i&&!GoalAdapter.closeCall(logits));
            require(Math.abs(logits[i]-10000-bias[i])<1e-7);
            row[i]=0;
        }
        require(GoalAdapter.closeCall(new double[8]));
        require(Arrays.equals(bias,GoalAdapter.scores(row,"123 ...")));
        require(Arrays.equals(GoalAdapter.scores(row,"lower rent"),GoalAdapter.scores(row,"LOWER Rent rent!")));
        Set<String> prompts=new HashSet<>();
        for(String split:new String[]{"train5","dev","test","fresh","contrast"}){
            int[] freq=new int[8];
            for(String line:Files.readAllLines(Paths.get("adapter/"+split+".tsv"))){
                String[] fields=line.split("\t");
                require(fields.length==2&&prompts.add(fields[1].trim().toLowerCase(Locale.ROOT)));
                freq[Integer.parseInt(fields[0])]++;
            }
            for(int i=0;i<8;i++){
                boolean focus=i==0||i==5;
                require(freq[i]==(split.equals("contrast")?(focus?12:0):split.equals("train5")?(focus?98:66):split.equals("fresh")&&focus?30:10));
            }
        }
        String examples=Files.readString(Paths.get("adapter/train.tsv")).trim()+"\n"+Files.readString(Paths.get("adapter/dev.tsv")).trim();
        require(GoalExamples.DATA.trim().equals(examples));
        require(GoalWords.scores("12345")==null);
        verify("fresh",36,84,105,83);
        verify("test",19,62,76,62);
        verify("contrast",12,4,11,8);
        Set<String> context=new HashSet<>();
        for(String split:new String[]{"train","dev","test","conversation"}){
            for(String rowText:Files.readAllLines(Paths.get("dialogue/"+split+".tsv"))){
                require(context.add(rowText.substring(0,rowText.lastIndexOf('\t')).trim().toLowerCase(Locale.ROOT)));
            }
        }
        require(context.size()==195);
        require(Files.readAllLines(Paths.get("dialogue/external.ids")).size()==47);
        compare("test",32,450);
        compare("hebrew",12,139);
        compare("reason",12,142);
        compare("talk",12,130);

        compare("external",47,1349);
        var samples=Files.readAllLines(Paths.get("dialogue/samples6.tsv"));
        require(samples.size()==65);
        for(int i=0;i<64;i++){
            String[] f=samples.get(i+1).split("\t");
            require(Integer.parseInt(f[0])==1+i/2&&Integer.parseInt(f[1])==i%2&&!f[4].isBlank());
        }
        System.out.println("Weight checks, splits, 115 reference responses and 64 historical chat outputs verified.");
    }
    static void compare(String name,int replies,int expectedTokens)throws Exception{
        var rows=Files.readAllLines(Paths.get("dialogue/"+name+"8.csv"));
        require(rows.size()==replies+1);
        double[] loss=new double[3];
        int total=0;
        for(int i=1;i<rows.size();i++){
            String[] fields=rows.get(i).split(",");
            require(Integer.parseInt(fields[0])==i&&fields.length==5);
            total+=Integer.parseInt(fields[1]);
            for(int j=0;j<3;j++){
                double value=Double.parseDouble(fields[j+2]);
                require(value>=0&&Double.isFinite(value));loss[j]+=value;
            }
        }
        require(total==expectedTokens);
        for(int j=0;j<3;j++)loss[j]=Math.exp(loss[j]/total);
        System.out.println(name+" perplexity, frozen / 0.007 / 0.008 "+Arrays.toString(loss));
    }
    static void verify(String split,int frozen,int old,int trained,int words)throws Exception{
        var prompts=Files.readAllLines(Paths.get("adapter/"+split+".tsv"));
        var a=Files.readAllLines(Paths.get("adapter/old-"+split+".csv"));
        var b=Files.readAllLines(Paths.get("adapter/new-"+split+".csv"));
        require(a.size()==prompts.size()+1&&a.size()==b.size());
        int[] hits=new int[8];
        for(int i=1;i<a.size();i++){
            String[] x=a.get(i).split(","),y=b.get(i).split(",");
            require(Integer.parseInt(y[0])==i&&prompts.get(i-1).startsWith(y[1]+"\t"));
            for(int k=0;k<3;k++)require(x[k].equals(y[k]));
            double[] wordScores=GoalWords.scores(prompts.get(i-1).split("\t",2)[1]);
            if(wordScores!=null&&GoalAdapter.best(wordScores)==Integer.parseInt(y[1]))words--;
            if(x[1].equals(x[2]))frozen--;
            if(x[1].equals(x[3]))old--;
            if(y[1].equals(y[3])){trained--;hits[Integer.parseInt(y[1])]++;}
        }
        require(frozen==0&&old==0&&trained==0&&words==0);
        if(split.equals("fresh"))require(Arrays.equals(hits,new int[]{27,8,7,8,8,29,9,9}));
        System.out.println(split+" hits "+Arrays.toString(hits));
    }
}

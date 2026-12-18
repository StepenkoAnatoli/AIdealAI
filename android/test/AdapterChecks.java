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
        require(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(chat)).equals("b7073e8173d8f306847c12b41ec8dd758c35ea76ba440f0992c5fb51bf3ead8d"));
        require(ChatWeights.IDS.length==663&&ChatWeights.W.length==8*(1025+663));
        require(ChatWeights.SCALE>0&&ChatWeights.SCALE<=1);
        for(float value:ChatWeights.W)require(Float.isFinite(value));
        for(int i=1;i<ChatWeights.IDS.length;i++) require(ChatWeights.IDS[i]>ChatWeights.IDS[i-1]);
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
        for(String split:new String[]{"train","dev","test"}){
            for(String rowText:Files.readAllLines(Paths.get("dialogue/"+split+".tsv"))){
                require(context.add(rowText.substring(0,rowText.lastIndexOf('\t')).trim().toLowerCase(Locale.ROOT)));
            }
        }
        require(context.size()==149);
        double base=0,adapted=0;
        int tokens=0;
        var rows=Files.readAllLines(Paths.get("dialogue/results.csv"));
        require(rows.size()==33);
        for(int i=1;i<rows.size();i++){
            String[] f=rows.get(i).split(",");
            require(Integer.parseInt(f[0])==i);
            tokens+=Integer.parseInt(f[1]);
            base+=Double.parseDouble(f[2]);adapted+=Double.parseDouble(f[3]);
        }
        require(tokens==450&&Math.abs(Math.exp(base/tokens)-19.183)<.001&&Math.abs(Math.exp(adapted/tokens)-15.317)<.001);
        var samples=Files.readAllLines(Paths.get("dialogue/samples.tsv"));
        require(samples.size()==65);
        for(int i=0;i<64;i++){
            String[] f=samples.get(i+1).split("\t");
            require(Integer.parseInt(f[0])==1+i/2&&Integer.parseInt(f[1])==i%2&&!f[4].isBlank()&&f[3].equals("false"));
        }
        System.out.println("Both weight digests, splits, 450 recorded test tokens and 64 paired chat outputs verified.");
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

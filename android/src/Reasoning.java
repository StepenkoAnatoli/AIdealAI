package io.github.stepenkoanatoli.aidealai;

import java.math.*;
import java.util.*;
import java.util.regex.*;

/** Route only complete expressions or explicit comparisons to deterministic tools. */
final class Reasoning {
    static final String N="([0-9]{1,12}(?:\\.[0-9]{1,6})?)";
    static final Pattern NUMBER=Pattern.compile(N);
    static final Pattern PERCENT=Pattern.compile(N+"(?:\\s*%| percent| אחוז(?:ים)?)\\s*(?:of |מ[- ]?)"+N);
    static final Pattern DISCOUNT=Pattern.compile(N+" (?:with |minus )"+N+"(?:%| percent)(?: off| discount)?");
    static final Pattern RATIO=Pattern.compile(N+" (?:out of|מתוך) "+N+"(?: as a percentage| באחוזים)?");
    static final Pattern SPENT=Pattern.compile("(?:i )?spent "+N+" (?:out )?of (?:my )?"+N+
        "(?: coins| dollars| shekels| euros)?[.,] (?:can i afford|can i buy|do i have enough for) (?:(?:a|an|the) [a-z]+ (?:for|costing) )?"+N+"(?: more)?");
    static final Pattern WALLET=Pattern.compile("i (?:had|have) "+N+"(?: coins| dollars| shekels| euros)?[, ]+(?:and )?(?:i )?spent "+N+
        "[.,] can i (?:afford|spend) "+N+"(?: more)?");
    static final Pattern ORDER=Pattern.compile("([a-z]+) is (older|taller|faster) than ([a-z]+)[.,] \\3 is \\2 than ([a-z]+)[.,] who is (?:the )?(youngest|oldest|tallest|shortest|fastest|slowest)",Pattern.CASE_INSENSITIVE);
    private static String fmt(BigDecimal x){return x.stripTrailingZeros().toPlainString();}
    private static final class Parser {
        final String q;
        int pos;
        boolean rounded;
        final List<String> steps=new ArrayList<>();
        Parser(String q){this.q=q;}
        boolean eat(char c){
            while(pos<q.length()&&q.charAt(pos)==' ')pos++;
            if(pos==q.length()||q.charAt(pos)!=c)return false;
            pos++;return true;
        }
        BigDecimal expression(int precedence){
            boolean negative=eat('-');
            BigDecimal x;
            if(eat('(')){
                x=expression(0);
                if(!eat(')'))throw new IllegalArgumentException();
            }else{
                Matcher m=NUMBER.matcher(q).region(pos,q.length());
                if(!m.lookingAt())throw new IllegalArgumentException();
                x=new BigDecimal(m.group());pos=m.end();
            }
            if(negative)x=x.negate();
            while(true){
                while(pos<q.length()&&q.charAt(pos)==' ')pos++;
                if(pos>=q.length())return x;
                char c=q.charAt(pos);int p=c=='*'||c=='/'?2:c=='+'||c=='-'?1:0;
                if(p<=precedence)return x;
                pos++;
                BigDecimal b=expression(p),a=x;
                if(c=='*')x=a.multiply(b);
                else if(c=='/')x=a.divide(b,MathContext.DECIMAL128);
                else if(c=='+')x=a.add(b);
                else x=a.subtract(b);
                if(steps.size()>=10||x.precision()>50||Math.abs(x.scale())>40)throw new IllegalArgumentException();
                String display=fmt(x.round(new MathContext(14)));
                rounded|=x.compareTo(new BigDecimal(display))!=0||(c=='/'&&x.multiply(b).compareTo(a)!=0);
                steps.add(fmt(a)+" "+(c=='*'?"×":c=='/'?"÷":c)+" "+fmt(b)+(rounded?" ≈ ":" = ")+display);
            }
        }
    }
    static String answer(String question){
        if(question.length()>180)return null;
        String raw=question.trim().replaceAll("\\s+"," ").replaceFirst("[?=]$","").trim();
        Matcher change=Pattern.compile("(?iu)(?:change from |from |מ-?)"+N+"% (?:to |ל-?)"+N+"%").matcher(raw);
        if(change.matches()){
            BigDecimal a=new BigDecimal(change.group(1)),b=new BigDecimal(change.group(2));
            BigDecimal d=b.subtract(a);
            boolean hebrew=raw.matches(".*[א-ת].*");
            String relative=a.signum()==0?(hebrew?"לא מוגדר מבסיס אפס":"undefined from zero"):
                fmt(d.movePointRight(2).divide(a,2,RoundingMode.HALF_UP))+"%";
            return fmt(b)+" − "+fmt(a)+" = "+fmt(d)+(hebrew?" נקודות אחוז. שינוי יחסי: ":" percentage points. Relative change: ")+relative+
                (hebrew?"\nהאם האוכלוסייה וההגדרה זהות? השינוי לבדו לא מוכיח סיבה.":
                    "\nCheck the population and definition. Change alone cannot prove cause.");
        }
        Matcher order=ORDER.matcher(raw);
        if(order.matches()){
            String measure=order.group(2).toLowerCase(Locale.ROOT),superlative=order.group(5).toLowerCase(Locale.ROOT);
            String[] poles=measure.equals("older")?new String[]{"oldest","youngest"}:
                measure.equals("taller")?new String[]{"tallest","shortest"}:new String[]{"fastest","slowest"};
            String a=order.group(1),b=order.group(3),c=order.group(4);
            if(a.equalsIgnoreCase(b)||a.equalsIgnoreCase(c)||b.equalsIgnoreCase(c))return null;
            if(!Arrays.asList(poles).contains(superlative))return null;
            return (superlative.equals(poles[0])?a:c)+" is the "+superlative+".\n"+a+" > "+b+" > "+c;
        }
        boolean he=raw.matches(".*[א-ת].*");
        String q=raw.toLowerCase(Locale.ROOT).replaceFirst("^(?:what is|what's|calculate|how much is|solve|כמה זה|כמה הם|כמה|חשב|תחשב) ","")
            .replace('×','*').replace('÷','/').replace('−','-');
        Matcher budget=SPENT.matcher(q);
        boolean reversed=budget.matches();
        if(!reversed)budget=WALLET.matcher(q);
        if(budget.matches()){
            BigDecimal start=new BigDecimal(budget.group(reversed?2:1));
            BigDecimal spent=new BigDecimal(budget.group(reversed?1:2));
            BigDecimal price=new BigDecimal(budget.group(3)),left=start.subtract(spent);
            return fmt(start)+" − "+fmt(spent)+" = "+fmt(left)+" left. "+
                (left.compareTo(price)>=0?"Yes. You would have "+fmt(left.subtract(price))+" left.":"No. You need "+fmt(price.subtract(left))+" more.");
        }
        Matcher percent=PERCENT.matcher(q),ratio=RATIO.matcher(q),discount=DISCOUNT.matcher(q);
        if(percent.matches())q=percent.group(1)+" / 100 * "+percent.group(2);
        else if(discount.matches())q=discount.group(1)+" * (100 - "+discount.group(2)+") / 100";
        boolean share=ratio.matches();
        if(share)q=ratio.group(1)+" * 100 / "+ratio.group(2);
        q=q.replaceAll(" (?:plus|ועוד|פלוס) "," + ").replaceAll(" (?:minus|פחות|מינוס) "," - ")
            .replaceAll(" (?:times|multiplied by|כפול|x) "," * ").replaceAll(" (?:divided by|חלקי) "," / ");
        if(!q.matches("[0-9. ()+*/-]+")||q.contains("--"))return null;
        try{
            Parser p=new Parser(q);BigDecimal result=p.expression(0);
            if(p.pos!=q.length()||p.steps.isEmpty())return null;
            String finalValue=fmt(result.round(new MathContext(14)));
            if(!p.steps.get(p.steps.size()-1).endsWith(" "+finalValue))p.steps.add((he?"תוצאה ":"Result ")+finalValue);
            return String.join("\n",p.steps)+(share?"%":"");
        }catch(ArithmeticException ex){return he?"אי אפשר לחלק באפס.":"Division by zero is undefined.";}
        catch(IllegalArgumentException ex){return null;}
    }
}

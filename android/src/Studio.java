package io.github.stepenkoanatoli.aidealai;

import android.app.Activity;
import android.content.res.ColorStateList;
import android.graphics.Typeface;
import android.graphics.drawable.*;
import android.os.Build;
import android.text.InputFilter;
import android.text.InputType;
import android.text.TextUtils;
import android.view.*;
import android.widget.*;

/** Shared native controls. All sizes are dp, text uses the user's font scale. */
abstract class Studio extends Activity {
    int bg,ink,muted,surface,stroke,accent,onAccent,tint,warm,amber,sky,blue;
    boolean night;
    int pad;
    static final int FULL=-1,WRAP=-2;
    void palette(boolean dark) {
        night=dark;
        bg=dark?0xff0e1822:0xfff5f7fb;
        ink=dark?0xfff2f6ef:0xff132942;
        muted=dark?0xffa8beb8:0xff536379;
        surface=dark?0xff182636:0xffffffff;
        stroke=dark?0xff344557:0xffdce4ed;
        accent=dark?0xff7be2cf:0xff00695f;
        onAccent=dark?0xff092f27:0xffffffff;
        tint=dark?0xff183f40:0xffdcf4ee;
        warm=dark?0xff453526:0xffffecd0;
        amber=dark?0xffffce90:0xff975215;
        sky=dark?0xff20384b:0xffe5edfc;
        blue=dark?0xffa4d4ff:0xff315e91;
        pad=getResources().getConfiguration().screenWidthDp<350?14:19;
        getWindow().setStatusBarColor(bg);
        getWindow().setNavigationBarColor(surface);
        getWindow().getDecorView().setSystemUiVisibility(night?0:View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR|View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);
        if(Build.VERSION.SDK_INT>=29)getWindow().setNavigationBarContrastEnforced(false);
    }
    int dp(float v){return Math.round(v*getResources().getDisplayMetrics().density);}
    boolean compactPhone(){
        android.content.res.Configuration cfg=getResources().getConfiguration();
        return cfg.screenWidthDp<350||cfg.screenHeightDp<675;
    }
    float fontScale(){return getResources().getConfiguration().fontScale;}
    GradientDrawable box(int fill,int radius,int border){
        GradientDrawable g=new GradientDrawable();
        g.setColor(fill);g.setCornerRadius(dp(radius));
        if(border!=0)g.setStroke(Math.max(1,dp(.85f)),border);
        return g;
    }
    void click(View v,Runnable action){
        if(action==null)return;
        v.setOnClickListener(x->action.run());v.setFocusable(true);
        v.setForeground(new RippleDrawable(ColorStateList.valueOf(night?0x30c3fae4:0x1b487c71),null,box(0xffffffff,14,0)));
    }
    void inset(View v,int x,int y){v.setPadding(dp(x),dp(y),dp(x),dp(y));}
    LinearLayout stack(boolean row){
        LinearLayout l=new LinearLayout(this);
        l.setOrientation(row?LinearLayout.HORIZONTAL:LinearLayout.VERTICAL);
        if(row)l.setGravity(Gravity.CENTER_VERTICAL);
        return l;
    }
    LinearLayout.LayoutParams lp(int w,int h,int top){
        LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(w<0?w:dp(w),h<0?h:dp(h));
        p.topMargin=dp(top);return p;
    }
    <T extends View> T put(LinearLayout parent,T view,int w,int h,int top){
        LinearLayout.LayoutParams p=lp(w,h,top);
        if(w==0)p.weight=1;
        parent.addView(view,p);return view;
    }
    void gap(LinearLayout parent,int size){put(parent,new Space(this),size,1,0);}
    void line(LinearLayout parent,int top){
        View rule=new View(this);rule.setBackgroundColor(stroke);put(parent,rule,FULL,1,top);
    }
    LinearLayout row(LinearLayout parent,int top){return put(parent,stack(true),FULL,WRAP,top);}
    LinearLayout card(LinearLayout parent,int top,int padding){
        LinearLayout panel=put(parent,stack(false),FULL,WRAP,top);
        panel.setBackground(box(surface,20,stroke));inset(panel,padding,padding);return panel;
    }
    TextView type(String text,int size,int color,boolean bold){
        TextView label=new TextView(this);
        label.setText(text);label.setTextSize(size);label.setTextColor(color);
        label.setTypeface(Typeface.create(bold?"sans-serif-medium":"sans-serif",Typeface.NORMAL));
        label.setIncludeFontPadding(false);label.setLineSpacing(dp(size>=16?3:2),1);
        label.setLetterSpacing(size>=17?-.018f:0);
        return label;
    }
    TextView text(LinearLayout parent,String s,int size,int color,boolean bold,int top){
        return put(parent,type(s,size,color,bold),parent.getOrientation()==LinearLayout.HORIZONTAL?0:FULL,WRAP,top);
    }
    TextView title(LinearLayout parent,String s){
        TextView t=text(parent,s,29,ink,true,5);t.setLetterSpacing(-.03f);return t;
    }
    TextView sub(LinearLayout parent,String s,int top){return text(parent,s,15,muted,false,top);}
    TextView caption(LinearLayout parent,String s,int top){
        TextView t=text(parent,s,12,muted,true,top);t.setLetterSpacing(.09f);return t;
    }
    void ellipsis(TextView t){t.setSingleLine();t.setEllipsize(TextUtils.TruncateAt.END);}
    TextView tag(LinearLayout parent,String s,int fg,int fill){
        TextView t=put(parent,type(s,12,fg,true),WRAP,WRAP,0);
        t.setBackground(box(fill,12,0));inset(t,9,5);return t;
    }
    Art.Icon icon(LinearLayout parent,String key,int fg,int fill,int area,int size){
        Art.Icon v=put(parent,new Art.Icon(this,key,fg,size),area,area,0);
        if(fill!=0)v.setBackground(box(fill,key.equals("logo")?area/3:area/2,0));
        v.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);return v;
    }
    Art.Icon logo(LinearLayout parent,int area){
        return icon(parent,"logo",0xffe9fff4,0xff106653,area,Math.round(area*.68f));
    }
    Art.Icon tool(LinearLayout parent,String key,String desc,Runnable action){
        Art.Icon v=icon(parent,key,ink,0,48,21);
        v.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_YES);
        v.setContentDescription(desc);click(v,action);return v;
    }
    LinearLayout action(LinearLayout parent,String key,String name,boolean primary,int top,Runnable run){
        int color=primary?onAccent:accent;
        LinearLayout b=row(parent,top);b.setMinimumHeight(dp(51));inset(b,12,10);
        b.setGravity(Gravity.CENTER);b.setBackground(box(primary?accent:tint,16,0));
        if(key!=null){icon(b,key,color,0,21,20);gap(b,9);}
        TextView t=put(b,type(name,16,color,true),WRAP,WRAP,0);
        t.setGravity(Gravity.CENTER);click(b,run);b.setContentDescription(name);return b;
    }
    LinearLayout link(LinearLayout parent,String glyph,String name,Runnable run){
        LinearLayout l=row(parent,4);l.setMinimumHeight(dp(48));l.setGravity(Gravity.CENTER);
        if(glyph!=null){icon(l,glyph,accent,0,20,18);gap(l,7);}
        put(l,type(name,15,accent,true),WRAP,WRAP,0);
        click(l,run);l.setContentDescription(name);return l;
    }
    EditText field(String contents,String hint,int lines,int limit){
        EditText e=new EditText(this);
        e.setInputType(InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_FLAG_CAP_SENTENCES|InputType.TYPE_TEXT_FLAG_MULTI_LINE);
        e.setTextDirection(View.TEXT_DIRECTION_FIRST_STRONG);e.setTextSize(16);e.setTextColor(ink);e.setHintTextColor(muted);e.setBackground(null);
        e.setMaxLines(lines);e.setFilters(new InputFilter[]{new InputFilter.LengthFilter(limit)});
        e.setHint(hint);e.setText(contents);e.setSelection(e.length());e.setGravity(Gravity.START|Gravity.CENTER_VERTICAL);
        e.setMinHeight(dp(48));e.setLineSpacing(dp(4),1);e.setPadding(0,dp(6),0,dp(6));
        e.setVerticalScrollBarEnabled(true);return e;
    }
    // The illustration always sits behind real text and never receives focus.
    void landscape(LinearLayout parent,String title,String note,boolean compact){
        FrameLayout frame=put(parent,new FrameLayout(this),FULL,WRAP,4);
        boolean small=!compact&&compactPhone();
        frame.setMinimumHeight(dp(compact?137:small?153:187));
        frame.setBackground(box(tint,24,0));frame.setClipToOutline(true);
        frame.addView(new Art.Valley(this,night),new FrameLayout.LayoutParams(FULL,FULL));
        LinearLayout labels=stack(false);
        labels.setPadding(dp(18),dp(compact?11:small?12:17),dp(9),dp(compact?78:small?76:89));
        frame.addView(labels,new FrameLayout.LayoutParams(FULL,WRAP));
        int font=compact?28:small?24:30;
        TextView t=text(labels,title,font,night?0xfffff6db:0xff103b35,false,0);
        t.setTypeface(Typeface.create("serif",Typeface.NORMAL));t.setLetterSpacing(-.033f);
        t.setLineSpacing(0,1);t.setMaxLines(2);
        t.setAutoSizeTextTypeUniformWithConfiguration(14,Math.round(font*Math.min(fontScale(),1.1f)),1,android.util.TypedValue.COMPLEX_UNIT_DIP);
        t.setLayoutParams(lp(FULL,compact?34:small?63:78,0));
        if(!compact)((LinearLayout.LayoutParams)t.getLayoutParams()).rightMargin=dp(76);
        if(note!=null){
            TextView subtitle=text(labels,note,13,night?0xffe6eee6:0xff264d44,true,0);
            subtitle.setMaxLines(1);
            subtitle.setAutoSizeTextTypeUniformWithConfiguration(10,13,1,android.util.TypedValue.COMPLEX_UNIT_DIP);
            subtitle.setLayoutParams(lp(FULL,18,0));
            ((LinearLayout.LayoutParams)subtitle.getLayoutParams()).rightMargin=dp(78);
        }
    }
    void meter(LinearLayout parent,int val,int max,int fill,int top){
        FrameLayout track=put(parent,new FrameLayout(this),FULL,8,top);
        track.setBackground(box(stroke,4,0));track.setClipToOutline(true);
        View level=new View(this);level.setBackground(box(fill,4,0));
        track.addView(level,new FrameLayout.LayoutParams(0,FULL));
        track.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            int width=Math.round((r-l)*Math.min(1f,Math.max(0,val)/(float)Math.max(1,max)));
            if(level.getLayoutParams().width!=width) {
                level.getLayoutParams().width=width;
                int x=v.getLayoutDirection()==View.LAYOUT_DIRECTION_RTL?r-l-width:0;
                level.layout(x,0,x+width,b-t);
            }
        });
    }
    int dialogTheme(){return night?android.R.style.Theme_Material_Dialog_Alert:android.R.style.Theme_Material_Light_Dialog_Alert;}
}

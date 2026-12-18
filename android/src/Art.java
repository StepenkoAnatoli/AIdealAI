package io.github.stepenkoanatoli.aidealai;

import android.content.Context;
import android.graphics.*;
import android.view.View;
import java.util.Random;

/** Resolution independent, drawn locally with no font or image downloads. */
final class Art {
    static Path path(String commands) {
        Path p=new Path();
        String[] t=commands.split(" ");
        for (int i=0;i<t.length;) {
            char op=t[i++].charAt(0);
            if(op=='Z'){p.close();continue;}
            float x=Float.parseFloat(t[i++]), y=Float.parseFloat(t[i++]);
            if(op=='M') p.moveTo(x,y);
            else if(op=='L') p.lineTo(x,y);
            else if(op=='Q') p.quadTo(x,y,Float.parseFloat(t[i++]),Float.parseFloat(t[i++]));
            else if(op=='C') p.cubicTo(x,y,Float.parseFloat(t[i++]),Float.parseFloat(t[i++]),Float.parseFloat(t[i++]),Float.parseFloat(t[i++]));
            else throw new IllegalArgumentException(commands);
        }
        return p;
    }

    static final class Icon extends View {
        final Paint pen=new Paint(Paint.ANTI_ALIAS_FLAG);
        final Path shape;
        final String glyph;
        final int tint;
        final float size;
        Icon(Context c,String id,int color,int dp) {
            super(c);glyph=id;tint=color;size=dp*getResources().getDisplayMetrics().density;
            pen.setStrokeCap(Paint.Cap.ROUND);pen.setStrokeJoin(Paint.Join.ROUND);pen.setStrokeWidth(1.8f);
            pen.setStyle(Paint.Style.STROKE);
            String s;
            switch (id) {
                case "logo":s="M 2 8 Q 12 8 11 18 Q 2 17 2 8 Z M 22 8 Q 12 8 13 18 Q 22 17 22 8 Z M 5 22 Q 12 17 19 22";break;
                case "chat":s="M 6 3 L 18 3 Q 22 3 22 8 L 22 14 Q 22 18 17 18 L 10 18 L 4 22 L 4 17 Q 2 16 2 13 L 2 7 Q 2 3 6 3 Z M 7 9 L 17 9 M 7 13 L 13 13";break;
                case "earth":s="M 2 12 L 22 12 M 12 2 C 6 7 6 17 12 22 C 18 17 18 7 12 2 Z";break;
                case "ideals":s="M 12 21 C 9 18 2 14 2 8 Q 2 3 7 3 Q 10 3 12 6 Q 14 3 17 3 Q 22 3 22 8 C 22 14 15 18 12 21 Z";break;
                case "layers":s="M 2 7 L 12 2 L 22 7 L 12 12 Z M 2 12 L 12 17 L 22 12 M 2 17 L 12 22 L 22 17";break;
                case "history":s="M 3 4 L 3 9 L 8 9 M 3 9 C 7 -3 24 2 21 15 C 19 23 8 24 4 17 M 12 7 L 12 12 L 16 14";break;
                case "moon":s="M 21 14 C 17 26 0 21 3 10 Q 4 5 10 3 Q 7 9 12 13 Q 16 16 21 14 Z";break;
                case "sun":s="M 12 1 L 12 4 M 12 20 L 12 23 M 1 12 L 4 12 M 20 12 L 23 12 M 4 4 L 6 6 M 18 18 L 20 20 M 4 20 L 6 18 M 18 6 L 20 4";break;
                case "back":s="M 20 12 L 4 12 M 11 5 L 4 12 L 11 19";break;
                case "arrow":s="M 4 12 L 20 12 M 13 5 L 20 12 L 13 19";break;
                case "right":s="M 9 6 L 15 12 L 9 18";break;
                case "down":s="M 6 9 L 12 15 L 18 9";break;
                case "send":s="M 12 20 L 12 4 M 5 11 L 12 4 L 19 11";break;
                case "stop":s="M 6 6 L 18 6 L 18 18 L 6 18 Z";break;
                case "plus":s="M 12 4 L 12 20 M 4 12 L 20 12";break;
                case "new":s="M 11 4 L 6 4 Q 3 4 3 7 L 3 18 Q 3 21 6 21 L 17 21 Q 20 21 20 18 L 20 13 M 9 15 L 10 11 L 19 2 L 22 5 L 13 14 Z";break;
                case "download":s="M 12 2 L 12 15 M 7 10 L 12 15 L 17 10 M 3 15 L 3 18 Q 3 21 6 21 L 18 21 Q 21 21 21 18 L 21 15";break;
                case "copy":s="M 8 8 L 21 8 L 21 21 L 8 21 Z M 4 16 L 3 16 L 3 3 L 16 3 L 16 4";break;
                case "again":s="M 3 4 L 3 9 L 8 9 M 21 20 L 21 15 L 16 15 M 3 9 C 6 1 16 0 21 8 M 21 15 C 18 23 8 24 3 16";break;
                case "delete":s="M 3 6 L 21 6 M 6 6 L 7 21 L 17 21 L 18 6 M 9 6 L 9 3 L 15 3 L 15 6 M 10 10 L 10 17 M 14 10 L 14 17";break;
                case "check":s="M 4 12 L 10 18 L 20 6";break;
                case "shield":s="M 12 2 L 21 6 L 20 13 Q 19 18 12 22 Q 5 18 4 13 L 3 6 Z M 8 12 L 11 15 L 16 9";break;
                case "balance":s="M 12 3 L 12 20 M 8 21 L 16 21 M 3 6 L 21 6 M 5 6 L 1 14 Q 5 19 9 14 L 5 6 M 19 6 L 15 14 Q 19 19 23 14 L 19 6";break;
                case "star":s="M 10 4 Q 11 12 18 13 Q 11 14 10 22 Q 9 14 2 13 Q 9 12 10 4 Z M 19 2 L 19 8 M 16 5 L 22 5";break;
                case "trend":s="M 3 19 L 3 5 M 3 19 L 21 19 M 7 14 L 11 10 L 15 13 L 21 6";break;
                case "book":s="M 12 7 Q 7 3 2 5 L 2 18 Q 7 16 12 20 Q 17 16 22 18 L 22 5 Q 17 3 12 7 L 12 20";break;
                case "phone":s="M 8 2 L 16 2 Q 19 2 19 5 L 19 19 Q 19 22 16 22 L 8 22 Q 5 22 5 19 L 5 5 Q 5 2 8 2 Z M 11 18 L 13 18";break;
                default:throw new IllegalArgumentException(id);
            }
            shape=path(s);
            if(id.equals("earth"))shape.addCircle(12,12,10,Path.Direction.CW);
            if(id.equals("sun"))shape.addCircle(12,12,4.5f,Path.Direction.CW);
        }
        @Override protected void onDraw(Canvas c) {
            c.save(); c.translate((getWidth()-size)/2,(getHeight()-size)/2);c.scale(size/24,size/24);
            pen.setColor(tint);
            if(glyph.equals("logo")){
                pen.setStyle(Paint.Style.FILL);pen.setColor(0xffffc96b);c.drawCircle(12,4.7f,3.2f,pen);
                pen.setColor(tint);
            }
            if(glyph.equals("stop"))pen.setStyle(Paint.Style.FILL);
            c.drawPath(shape,pen);c.restore();
        }
    }

    /** Layered valley, bridge and river. Coordinates are in a 360 by 200 artboard. */
    static final class Valley extends View {
        private final boolean night;
        private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        private final int[] shades;
        private final Path[] contours={
            path("M 0 120 L 41 111 L 64 115 L 94 103 L 126 115 L 147 109 L 166 111 L 206 88 L 224 94 L 255 74 L 272 85 L 289 80 L 315 96 L 360 68 L 360 200 L 0 200 Z"),
            path("M 0 135 L 71 117 L 117 126 L 195 110 L 218 103 L 236 107 L 268 96 L 290 100 L 340 80 L 360 87 L 360 200 L 0 200 Z"),
            path("M 0 94 C 74 98 85 131 183 126 C 224 123 257 101 360 94 L 360 200 L 0 200 Z"),
            path("M 0 111 Q 65 114 127 135 Q 171 147 218 129 Q 300 94 360 104 L 360 200 L 0 200 Z"),
            path("M 0 123 C 55 122 100 153 190 139 C 267 130 306 153 360 119 L 360 200 L 0 200 Z")
        };
        private final Path river=path("M 171 137 C 270 135 260 147 211 150 C 128 155 152 159 208 161 C 312 164 283 186 221 200 L 93 200 C 217 170 302 177 171 166 C 118 162 138 152 206 148 C 250 145 265 138 171 137 Z");
        private final Path near=path("M 0 145 C 64 133 106 179 217 173 C 192 179 146 191 116 200 L 0 200 Z M 360 133 C 320 161 290 173 209 200 L 360 200 Z");
        private final Path bank=path("M 0 159 C 57 156 91 192 153 187 L 115 200 L 0 200 Z M 360 165 C 332 179 306 173 260 200 L 360 200 Z");
        Valley(Context c, boolean night) {
            super(c);this.night=night;
            shades=night?new int[]{0xff586688,0xff405675,0xff344f68,0xff27535e,0xff306064,0xffa2cac3,0xff133e46,0xff092b32}:
                new int[]{0xffc4c7ad,0xff94b9a9,0xff71a596,0xff428479,0xff92b381,0xffffe6a7,0xff25665b,0xff0c463f};
        }
        private void shape(Canvas c,Path path,int color){p.setColor(color);c.drawPath(path,p);}
        private void tree(Canvas c,float x,float y,float h,int color) {
            p.setColor(color);
            c.drawRect(x-h*.025f,y-h*.57f,x+h*.025f,y,p);
            for(int k=0;k<3;k++){
                float w=h*(.098f+.033f*k),top=y-h*(1-.20f*k);
                Path t=new Path();t.moveTo(x,top);t.lineTo(x+w,top+h*.45f);t.lineTo(x-w,top+h*.45f);t.close();
                c.drawPath(t,p);
            }
        }
        @Override protected void onDraw(Canvas c) {
            float w=getWidth(),h=getHeight(); if(w<=0||h<=0)return;
            c.save();
            Path edge=new Path();float corner=24*getResources().getDisplayMetrics().density;
            edge.addRoundRect(0,0,w,h,corner,corner,Path.Direction.CW);c.clipPath(edge);
            c.scale(w/360,h/200);
            Random r=new Random(97);
            p.setShader(new LinearGradient(0,0,40,152,night?0xff142e47:0xffd3ebe4,night?0xff9b7892:0xffffe6bc,Shader.TileMode.CLAMP));
            c.drawRect(0,0,360,200,p);p.setShader(null);
            if(night){p.setColor(0x97fff7ca);for(int i=0;i<56;i++)c.drawCircle(r.nextInt(360),r.nextInt(105),.3f+r.nextFloat()*.7f,p);}
            c.save();c.translate(283,62);c.scale(1,200*w/(360*h));
            p.setColor(night?0x212dc1c6:0x5effe2a7);c.drawCircle(0,0,52,p);
            p.setColor(night?0x25e6dcd8:0x90ffda90);c.drawCircle(0,0,40,p);
            p.setColor(night?0xfffff0c4:0xffffaf50);c.drawCircle(0,0,28,p);
            p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(.8f);p.setColor(0x88ffffff);
            c.drawCircle(0,0,61,p);c.drawCircle(0,0,70,p);
            c.restore();
            p.setColor(night?0xffc8dbd0:0xff35564e);p.setStrokeWidth(1.3f);
            for (int j=0;j<3;j++) {
                c.save();c.translate(307+j*14,37-j*10+(j==2?14:0));c.rotate(-9);
                c.drawPath(path("M -6 -2 Q -2 -2 0 1 Q 2 -2 6 -2"),p);c.restore();
            }
            p.setStyle(Paint.Style.FILL);
            for(int i=0;i<4;i++)shape(c,contours[i],shades[i]);
            // A line of arches links the two sides of the valley.
            p.setColor(night?0xffb09392:0xffeed3a6);p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(2);
            c.drawLine(107,123,271,123,p);
            for(int i=111;i<261;i+=15) {
                c.drawArc(i,124,i+15,147,180,180,false,p);
                c.drawLine(i,135,i,143,p);
            }
            p.setStyle(Paint.Style.FILL);
            for(int i=0;i<14;i++) {
                float x=246+r.nextInt(86),y=129-(x-246)*.18f+r.nextInt(6),b=4+r.nextInt(6);
                p.setColor(night?0xff7f7180:0xffffe8ba);c.drawRect(x,y-b,x+b,y,p);
                Path roof=new Path();roof.moveTo(x-1,y-b);roof.lineTo(x+b*.5f,y-b*1.55f);roof.lineTo(x+b+1,y-b);roof.close();
                shape(c,roof,night?0xff584254:0xffbd6239);p.setColor(night?0xffffd77d:0xff8c6140);
                c.drawRect(x+b*.35f,y-b*.7f,x+b*.65f,y-b*.28f,p);
            }
            shape(c,contours[4],shades[4]);shape(c,river,shades[5]);
            for(int i=0;i<90;i++) {
                float x=r.nextFloat()*360;
                if(x<114||x>280) tree(c,x,139+13*(float)Math.sin(x/94),4+r.nextFloat()*16,shades[3]);
            }
            shape(c,near,shades[6]);
            p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(1);p.setColor(0x47bfe2b2);
            for(int i=0;i<4;i++) {c.save();c.translate(0,i*4);c.drawPath(path("M 54 149 Q 124 182 190 175 M 294 182 Q 326 171 364 144"),p);c.restore();}
            p.setStyle(Paint.Style.FILL);shape(c,bank,shades[7]);
            for(int i=0;i<21;i++){
                float x=r.nextFloat()*89;
                tree(c,x,167+.28f*x,10+r.nextFloat()*38,shades[7]);
                tree(c,360-x*.78f,168+.27f*x,9+r.nextFloat()*31,shades[7]);
            }
            tree(c,18,166,73,shades[7]);tree(c,340,177,70,shades[7]);
            for(int i=0;i<80;i++) {
                float x=r.nextFloat()*340;
                if (x>139 && x<277) continue;
                p.setColor(i%3==0?0xffedb460:0x908ebc87);c.drawCircle(x,187+r.nextFloat()*14,.45f+r.nextFloat()*.85f,p);
            }
            c.restore();
        }
    }
}

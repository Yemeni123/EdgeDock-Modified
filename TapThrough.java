package com.edgedock.app;

import android.accessibilityservice.AccessibilityService;
import android.accessibilityservice.GestureDescription;
import android.content.*;
import android.graphics.Path;
import android.os.*;
import android.view.*;
import java.util.WeakHashMap;

public final class TapThrough {
    private static final String ACTION="com.edgedock.app.TAP_THROUGH";
    private static final Handler MAIN=new Handler(Looper.getMainLooper());
    private static final WeakHashMap<View,Touch> touches=new WeakHashMap<>();
    private static BroadcastReceiver receiver;
    private static class Touch {
        float x,y; long time; boolean moved;
        Touch(MotionEvent e){x=e.getRawX();y=e.getRawY();time=e.getEventTime();}
    }
    public static void connect(AccessibilityService s) {
        if(Build.VERSION.SDK_INT<24 || receiver!=null)return;
        receiver=new BroadcastReceiver(){
            public void onReceive(Context c,Intent i){
                if(!ACTION.equals(i.getAction()))return;
                float x=i.getFloatExtra("x",-1),y=i.getFloatExtra("y",-1);
                if(x<0||y<0)return;
                MAIN.postDelayed(()->{
                    try {
                        Path p=new Path();p.moveTo(x,y);
                        s.dispatchGesture(new GestureDescription.Builder().addStroke(new GestureDescription.StrokeDescription(p,0,50)).build(),null,null);
                    } catch(RuntimeException ignored){}
                },40);
            }
        };
        if(Build.VERSION.SDK_INT>=33)s.registerReceiver(receiver,new IntentFilter(ACTION),Context.RECEIVER_NOT_EXPORTED);
        else s.registerReceiver(receiver,new IntentFilter(ACTION),"com.edgedock.app.TAP_THROUGH_PRIVATE",null);
    }
    public static void disconnect(AccessibilityService s){
        if(receiver!=null){try{s.unregisterReceiver(receiver);}catch(RuntimeException ignored){}receiver=null;}
    }
    public static void observe(View v,MotionEvent e){
        try{
            int mode=((Number)v.getClass().getMethod("getPrefs").invoke(v).getClass().getMethod("getOpenMode").invoke(v.getClass().getMethod("getPrefs").invoke(v))).intValue();
            if(mode!=0||Build.VERSION.SDK_INT<24){touches.remove(v);return;}
            int action=e.getActionMasked();
            if(action==MotionEvent.ACTION_DOWN){touches.put(v,new Touch(e));return;}
            Touch t=touches.get(v);if(t==null)return;
            float slop=8*v.getResources().getDisplayMetrics().density;
            if(Math.abs(e.getRawX()-t.x)>slop||Math.abs(e.getRawY()-t.y)>slop||e.getPointerCount()!=1)t.moved=true;
            if(action==MotionEvent.ACTION_CANCEL||action==MotionEvent.ACTION_POINTER_DOWN){touches.remove(v);return;}
            if(action==MotionEvent.ACTION_UP){
                touches.remove(v);
                if(!t.moved&&e.getEventTime()-t.time<500){float x=e.getRawX(),y=e.getRawY();v.post(()->forward(v,x,y));}
            }
        }catch(Exception ignored){}
    }
    private static void forward(View v,float x,float y){
        if(!v.isAttachedToWindow()||!(v.getLayoutParams() instanceof WindowManager.LayoutParams))return;
        WindowManager wm=(WindowManager)v.getContext().getSystemService(Context.WINDOW_SERVICE);
        WindowManager.LayoutParams lp=(WindowManager.LayoutParams)v.getLayoutParams();
        int flags=lp.flags;float alpha=lp.alpha;
        try{
            lp.flags|=WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE;lp.alpha=0;
            wm.updateViewLayout(v,lp);
            MAIN.postDelayed(()->{
                try{
                    Intent i=new Intent(ACTION).setPackage(v.getContext().getPackageName()).putExtra("x",x).putExtra("y",y);
                    v.getContext().sendBroadcast(i);
                }catch(RuntimeException ignored){}
            },40);
        }catch(RuntimeException ignored){}
        finally{
            MAIN.postDelayed(()->{
                lp.flags=flags;lp.alpha=alpha;
                try{if(v.isAttachedToWindow())wm.updateViewLayout(v,lp);}catch(RuntimeException ignored){}
            },350);
        }
    }
}

from pathlib import Path
import xml.etree.ElementTree as ET
p=Path("decoded")
a="{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android",a[1:-1])
m=p/"AndroidManifest.xml"
t=ET.parse(m)
app=t.getroot().find("application")
old=next(s for s in app.findall("service") if s.get(a+"name","").endswith("OverlayService"))
old.set(a+"stopWithTask","false")
s=ET.SubElement(app,"service",{a+"name":"com.edgedock.app.DockAccessibilityService",a+"permission":"android.permission.BIND_ACCESSIBILITY_SERVICE",a+"exported":"true",a+"process":":dock_guard",a+"label":"EdgeDock – שמירת הבאנר"})
f=ET.SubElement(s,"intent-filter")
ET.SubElement(f,"action",{a+"name":"android.accessibilityservice.AccessibilityService"})
ET.SubElement(s,"meta-data",{a+"name":"android.accessibilityservice",a+"resource":"@xml/dock_accessibility"})
t.write(m,encoding="utf-8",xml_declaration=True)
x=p/"res/xml/dock_accessibility.xml"
x.parent.mkdir(parents=True,exist_ok=True)
x.write_text('<accessibility-service xmlns:android="http://schemas.android.com/apk/res/android" android:accessibilityFeedbackType="feedbackGeneric" android:canRetrieveWindowContent="false" android:notificationTimeout="1000" />')
d=next(p.glob("smali*/com/edgedock/app/OverlayService.smali")).parent
(d/"DockAccessibilityService.smali").write_text(""".class public Lcom/edgedock/app/DockAccessibilityService;
.super Landroid/accessibilityservice/AccessibilityService;
.implements Ljava/lang/Runnable;

.field private handler:Landroid/os/Handler;

.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Landroid/accessibilityservice/AccessibilityService;-><init>()V
    return-void
.end method

.method protected onServiceConnected()V
    .locals 2
    invoke-super {p0}, Landroid/accessibilityservice/AccessibilityService;->onServiceConnected()V
    new-instance v0, Landroid/os/Handler;
    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;
    move-result-object v1
    invoke-direct {v0,v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V
    iput-object v0,p0,Lcom/edgedock/app/DockAccessibilityService;->handler:Landroid/os/Handler;
    invoke-virtual {p0}, Lcom/edgedock/app/DockAccessibilityService;->run()V
    return-void
.end method

.method public run()V
    .locals 5
    :try_start
    invoke-static {p0}, Landroid/provider/Settings;->canDrawOverlays(Landroid/content/Context;)Z
    move-result v0
    if-eqz v0, :schedule
    const-string v0, "activity"
    invoke-virtual {p0,v0}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v0
    check-cast v0,Landroid/app/ActivityManager;
    const/16 v1, 0x7fff
    invoke-virtual {v0,v1}, Landroid/app/ActivityManager;->getRunningServices(I)Ljava/util/List;
    move-result-object v0
    invoke-interface {v0}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    move-result-object v0
    :loop
    invoke-interface {v0}, Ljava/util/Iterator;->hasNext()Z
    move-result v1
    if-eqz v1, :start
    invoke-interface {v0}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v1
    check-cast v1,Landroid/app/ActivityManager$RunningServiceInfo;
    iget-object v1,v1,Landroid/app/ActivityManager$RunningServiceInfo;->service:Landroid/content/ComponentName;
    invoke-virtual {v1}, Landroid/content/ComponentName;->getClassName()Ljava/lang/String;
    move-result-object v1
    const-string v2,"com.edgedock.app.OverlayService"
    invoke-virtual {v2,v1}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-nez v1, :schedule
    goto :loop
    :start
    new-instance v0,Lcom/edgedock/app/PrefsStore;
    invoke-direct {v0,p0}, Lcom/edgedock/app/PrefsStore;-><init>(Landroid/content/Context;)V
    invoke-virtual {v0}, Lcom/edgedock/app/PrefsStore;->getServiceWanted()Z
    move-result v1
    if-eqz v1,:schedule
    invoke-virtual {v0}, Lcom/edgedock/app/PrefsStore;->getPaused()Z
    move-result v1
    if-nez v1,:schedule
    new-instance v0,Landroid/content/Intent;
    const-class v1,Lcom/edgedock/app/OverlayService;
    invoke-direct {v0,p0,v1}, Landroid/content/Intent;-><init>(Landroid/content/Context;Ljava/lang/Class;)V
    sget v1,Landroid/os/Build$VERSION;->SDK_INT:I
    const/16 v2,0x1a
    if-lt v1,v2,:legacy
    invoke-virtual {p0,v0}, Landroid/content/Context;->startForegroundService(Landroid/content/Intent;)Landroid/content/ComponentName;
    goto :schedule
    :legacy
    invoke-virtual {p0,v0}, Landroid/content/Context;->startService(Landroid/content/Intent;)Landroid/content/ComponentName;
    :try_end
    .catch Ljava/lang/Exception; {:try_start .. :try_end} :failed
    goto :schedule
    :failed
    move-exception v0
    const-string v1,"EdgeDockGuard"
    const-string v2,"Unable to restore overlay"
    invoke-static {v1,v2,v0}, Landroid/util/Log;->w(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    :schedule
    iget-object v0,p0,Lcom/edgedock/app/DockAccessibilityService;->handler:Landroid/os/Handler;
    if-eqz v0,:done
    const-wide/16 v1,0x7d0
    invoke-virtual {v0,p0,v1,v2}, Landroid/os/Handler;->postDelayed(Ljava/lang/Runnable;J)Z
    :done
    return-void
.end method

.method public onAccessibilityEvent(Landroid/view/accessibility/AccessibilityEvent;)V
    .locals 0
    return-void
.end method

.method public onInterrupt()V
    .locals 0
    return-void
.end method

.method public onDestroy()V
    .locals 1
    iget-object v0,p0,Lcom/edgedock/app/DockAccessibilityService;->handler:Landroid/os/Handler;
    if-eqz v0,:done
    invoke-virtual {v0,p0}, Landroid/os/Handler;->removeCallbacks(Ljava/lang/Runnable;)V
    const/4 v0,0x0
    iput-object v0,p0,Lcom/edgedock/app/DockAccessibilityService;->handler:Landroid/os/Handler;
    :done
    invoke-super {p0}, Landroid/accessibilityservice/AccessibilityService;->onDestroy()V
    return-void
.end method
""")

# Add a native accessibility shortcut below the existing Compose content.
import re
main=d/"MainActivity.smali"
src=main.read_text()
pat=r'(?ms)(^\.method [^\n]*\bonCreate\(Landroid/os/Bundle;\)V\n)(.*?)(^\.end method)'
def hook(match):
    body,n=re.subn(r'(?m)^(\s*)return-void\s*$',r'\1invoke-static/range {p0 .. p0}, Lcom/edgedock/app/AccessibilityShortcut;->install(Landroid/app/Activity;)V\n\1return-void',match[2])
    assert n, "No onCreate return"
    return match[1]+body+"\n"+match[3]
src,n=re.subn(pat,hook,src)
assert n==1, "MainActivity onCreate not found"
main.write_text(src)
(d/"AccessibilityShortcut.smali").write_text(""" .class public Lcom/edgedock/app/AccessibilityShortcut;
.super Ljava/lang/Object;
.implements Landroid/view/View$OnClickListener;

.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method

.method public static install(Landroid/app/Activity;)V
    .locals 9
    const v0,0x1020002
    invoke-virtual {p0,v0}, Landroid/app/Activity;->findViewById(I)Landroid/view/View;
    move-result-object v0
    instance-of v1,v0,Landroid/widget/FrameLayout;
    if-eqz v1,:done
    check-cast v0,Landroid/widget/FrameLayout;
    const-string v1,"edgedock_accessibility_shortcut"
    invoke-virtual {v0,v1}, Landroid/view/View;->findViewWithTag(Ljava/lang/Object;)Landroid/view/View;
    move-result-object v2
    if-nez v2,:done
    invoke-virtual {p0}, Landroid/app/Activity;->getResources()Landroid/content/res/Resources;
    move-result-object v2
    invoke-virtual {v2}, Landroid/content/res/Resources;->getDisplayMetrics()Landroid/util/DisplayMetrics;
    move-result-object v2
    iget v2,v2,Landroid/util/DisplayMetrics;->density:F
    const/high16 v3,0x42400000
    mul-float/2addr v3,v2
    float-to-int v3,v3
    const/high16 v4,0x41c00000
    mul-float/2addr v4,v2
    float-to-int v4,v4
    add-int v5,v3,v4
    const/4 v6,0x0
    invoke-virtual {v0,v6}, Landroid/widget/FrameLayout;->getChildAt(I)Landroid/view/View;
    move-result-object v6
    if-eqz v6,:done
    invoke-virtual {v6}, Landroid/view/View;->getLayoutParams()Landroid/view/ViewGroup$LayoutParams;
    move-result-object v7
    instance-of v8,v7,Landroid/widget/FrameLayout$LayoutParams;
    if-eqz v8,:done
    check-cast v7,Landroid/widget/FrameLayout$LayoutParams;
    iget v8,v7,Landroid/widget/FrameLayout$LayoutParams;->bottomMargin:I
    add-int/2addr v8,v5
    iput v8,v7,Landroid/widget/FrameLayout$LayoutParams;->bottomMargin:I
    invoke-virtual {v6,v7}, Landroid/view/View;->setLayoutParams(Landroid/view/ViewGroup$LayoutParams;)V
    new-instance v6,Landroid/widget/Button;
    invoke-direct {v6,p0}, Landroid/widget/Button;-><init>(Landroid/content/Context;)V
    invoke-virtual {v6,v1}, Landroid/view/View;->setTag(Ljava/lang/Object;)V
    const-string v1,"הפעלת שירות נגישות"
    invoke-virtual {v6,v1}, Landroid/widget/Button;->setText(Ljava/lang/CharSequence;)V
    invoke-static {v6}, Lcom/edgedock/app/TapThrough;->styleAccessibilityButton(Landroid/widget/Button;)V
    new-instance v1,Lcom/edgedock/app/AccessibilityShortcut;
    invoke-direct {v1}, Lcom/edgedock/app/AccessibilityShortcut;-><init>()V
    invoke-virtual {v6,v1}, Landroid/view/View;->setOnClickListener(Landroid/view/View$OnClickListener;)V
    new-instance v1,Landroid/widget/FrameLayout$LayoutParams;
    const/4 v2,-0x1
    const/16 v5,0x50
    invoke-direct {v1,v2,v3,v5}, Landroid/widget/FrameLayout$LayoutParams;-><init>(III)V
    iput v4,v1,Landroid/widget/FrameLayout$LayoutParams;->bottomMargin:I
    mul-int/lit8 v2,v4,0x2
    div-int/lit8 v2,v2,0x3
    iput v2,v1,Landroid/widget/FrameLayout$LayoutParams;->leftMargin:I
    iput v2,v1,Landroid/widget/FrameLayout$LayoutParams;->rightMargin:I
    invoke-virtual {v0,v6,v1}, Landroid/widget/FrameLayout;->addView(Landroid/view/View;Landroid/view/ViewGroup$LayoutParams;)V
    :done
    return-void
.end method

.method public onClick(Landroid/view/View;)V
    .locals 3
    invoke-virtual {p1}, Landroid/view/View;->getContext()Landroid/content/Context;
    move-result-object v0
    new-instance v1,Landroid/content/Intent;
    const-string v2,"android.settings.ACCESSIBILITY_SETTINGS"
    invoke-direct {v1,v2}, Landroid/content/Intent;-><init>(Ljava/lang/String;)V
    invoke-virtual {v0,v1}, Landroid/content/Context;->startActivity(Landroid/content/Intent;)V
    return-void
.end method
""".lstrip())

# Enable gesture replay only for user taps on the swipe handle.
root=t.getroot()
ET.SubElement(root,"permission",{a+"name":"com.edgedock.app.TAP_THROUGH_PRIVATE",a+"protectionLevel":"signature"})
ET.SubElement(root,"uses-permission",{a+"name":"com.edgedock.app.TAP_THROUGH_PRIVATE"})
t.write(m,encoding="utf-8",xml_declaration=True)
x.write_text(x.read_text().replace('android:canRetrieveWindowContent="false"','android:canRetrieveWindowContent="false" android:canPerformGestures="true"'))
def insert_entry(file,signature,call):
    src=file.read_text()
    pattern=r'(?m)(^\.method [^\n]*'+re.escape(signature)+r'\n\s*\.locals \d+\n)'
    src,n=re.subn(pattern,lambda m:m[1]+"    "+call+"\n",src)
    assert n==1,(file,signature,n)
    file.write_text(src)
insert_entry(d/"HandleView.smali","onTouchEvent(Landroid/view/MotionEvent;)Z","invoke-static/range {p0 .. p1}, Lcom/edgedock/app/TapThrough;->observe(Landroid/view/View;Landroid/view/MotionEvent;)V")
insert_entry(d/"DockAccessibilityService.smali","onServiceConnected()V","invoke-static/range {p0 .. p0}, Lcom/edgedock/app/TapThrough;->connect(Landroid/accessibilityservice/AccessibilityService;)V")
insert_entry(d/"DockAccessibilityService.smali","onDestroy()V","invoke-static/range {p0 .. p0}, Lcom/edgedock/app/TapThrough;->disconnect(Landroid/accessibilityservice/AccessibilityService;)V")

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

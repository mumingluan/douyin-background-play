package com.axuan.douyinbackgroundplay;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.concurrent.atomic.AtomicBoolean;
import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.XC_MethodHook;
import de.robv.android.xposed.XposedBridge;
import de.robv.android.xposed.callbacks.XC_LoadPackage;

public final class Hook implements IXposedHookLoadPackage {
    private static final String TARGET = "com.ss.android.ugc.aweme";
    private static final String MODEL = TARGET + ".feed.model.";
    private static final AtomicBoolean attached = new AtomicBoolean();

    @Override public void handleLoadPackage(XC_LoadPackage.LoadPackageParam p) {
        if (!TARGET.equals(p.packageName) || !TARGET.equals(p.processName) || !attached.compareAndSet(false, true)) return;
        try {
            Class<?> status = Class.forName(MODEL + "AwemeStatus", false, p.classLoader);
            Class<?> aweme = Class.forName(MODEL + "Aweme", false, p.classLoader);
            final Field flag = StatusPolicy.resolve(status);
            Method getter = aweme.getDeclaredMethod("getStatus");
            if (getter.getReturnType() != status) throw new IllegalStateException("Unexpected getStatus return type");
            XposedBridge.hookMethod(getter, new XC_MethodHook() {
                private final AtomicBoolean observed = new AtomicBoolean();
                private final AtomicBoolean failed = new AtomicBoolean();
                @Override protected void afterHookedMethod(MethodHookParam p) {
                    if (p.hasThrowable() || failed.get()) return;
                    try {
                        if (StatusPolicy.allow(flag, p.getResult()) && observed.compareAndSet(false, true))
                            log("Applied listen_video_status 1 -> 0");
                    } catch (Throwable error) {
                        if (failed.compareAndSet(false, true)) log("Stopped: " + error.getClass().getSimpleName());
                    }
                }
            });
            log("Ready; semantic status field resolved");
        } catch (Throwable error) {
            log("Inactive: " + error.getClass().getSimpleName());
        }
    }
    private static void log(String text) { XposedBridge.log("[DouyinBackgroundPlay] " + text); }
}

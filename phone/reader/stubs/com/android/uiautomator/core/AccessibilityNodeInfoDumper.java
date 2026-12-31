package com.android.uiautomator.core;

/** Only a shape to compile against. The phone has the real one, in uiautomator.jar. */
public class AccessibilityNodeInfoDumper {
    public static native void dumpWindowToFile(
            android.view.accessibility.AccessibilityNodeInfo root, java.io.File file,
            int rotation, int width, int height);
}

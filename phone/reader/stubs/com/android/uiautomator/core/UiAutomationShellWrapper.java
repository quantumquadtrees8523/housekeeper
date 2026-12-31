package com.android.uiautomator.core;

/** Only a shape to compile against. The phone has the real one, in uiautomator.jar. */
public class UiAutomationShellWrapper {
    public native void connect();
    public native void disconnect();
    public native android.app.UiAutomation getUiAutomation();
}

package android.app;

/** Only a shape to compile against. The phone has the real one, inside Android. */
public class ActivityThread {
    public static native ActivityThread systemMain();
    public native android.app.ContextImpl getSystemContext();
}

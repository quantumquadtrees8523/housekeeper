package android.hardware.display;

/** Only a shape to compile against. The phone has the real one, inside Android. */
public class DisplayManagerGlobal {
    public static native DisplayManagerGlobal getInstance();
    public native android.view.Display getRealDisplay(int id);
}

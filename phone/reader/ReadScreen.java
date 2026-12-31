import android.app.UiAutomation;
import android.graphics.Point;
import android.hardware.display.DisplayManagerGlobal;
import android.view.Display;
import android.view.accessibility.AccessibilityNodeInfo;
import com.android.uiautomator.core.AccessibilityNodeInfoDumper;
import com.android.uiautomator.core.UiAutomationShellWrapper;
import java.io.File;
import java.util.concurrent.TimeoutException;

/**
 * Describes the screen as XML, like Android's own "uiautomator dump".
 *
 * That one gives up when something on the screen never stops moving, as on many apps' first
 * screens. This waits a little for the screen to hold still, and then reads it as it is.
 *
 *   CLASSPATH=/system/framework/uiautomator.jar:reader.jar app_process / ReadScreen <file>
 */
public final class ReadScreen {
    private static final long STILL_MS = 500;
    private static final long WAIT_MS = 3000;
    private static final int TRIES = 10;

    private ReadScreen() {}

    public static void main(String[] args) throws Exception {
        UiAutomationShellWrapper wrapper = new UiAutomationShellWrapper();
        wrapper.connect();
        int status = 1;
        try {
            UiAutomation phone = wrapper.getUiAutomation();
            try {
                phone.waitForIdle(STILL_MS, WAIT_MS);
            } catch (TimeoutException moving) {
                // Then it is read while it moves.
            }
            AccessibilityNodeInfo root = null;
            for (int i = 0; i < TRIES && root == null; i++) {
                root = phone.getRootInActiveWindow();
                if (root == null) {
                    Thread.sleep(200);
                }
            }
            if (root != null) {
                Display display =
                        DisplayManagerGlobal.getInstance().getRealDisplay(Display.DEFAULT_DISPLAY);
                Point size = new Point();
                display.getSize(size);
                AccessibilityNodeInfoDumper.dumpWindowToFile(
                        root, new File(args[0]), display.getRotation(), size.x, size.y);
                status = 0;
            }
        } finally {
            wrapper.disconnect();
        }
        System.exit(status);
    }
}

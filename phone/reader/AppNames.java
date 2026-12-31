import android.app.ActivityThread;
import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.os.Looper;

/**
 * Prints the apps that were added to the phone, one to a line: its id, a tab, and the name people know it by.
 *
 *   CLASSPATH=reader.jar app_process / AppNames
 */
public final class AppNames {
    private AppNames() {}

    public static void main(String[] args) {
        Looper.prepareMainLooper();  // Android's own part of a program won't start without one
        Context whole = ActivityThread.systemMain().getSystemContext();  // its own type is closed to us
        PackageManager apps = whole.getPackageManager();
        for (ApplicationInfo app : apps.getInstalledApplications(0)) {
            if ((app.flags & ApplicationInfo.FLAG_SYSTEM) == 0) {
                String name = String.valueOf(apps.getApplicationLabel(app));
                System.out.println(app.packageName + "\t" + name.replaceAll("\\s+", " ").trim());
            }
        }
        System.exit(0);
    }
}

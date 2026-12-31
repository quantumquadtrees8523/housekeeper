package house.standin;

import android.app.Activity;
import android.os.Bundle;
import android.text.InputType;
import android.text.method.HideReturnsTransformationMethod;
import android.text.method.PasswordTransformationMethod;
import android.view.View;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.SeekBar;
import android.widget.Switch;
import android.widget.TextView;

/** A pretend maker's app: a sign-in, a lamp, and things that must wait for a yes. */
public class Main extends Activity implements SeekBar.OnSeekBarChangeListener {
  private static final String EMAIL = "someone@example.com";
  private static final String PASSWORD = "Stand-in %s 7'pass";

  private LinearLayout page;
  private TextView level;

  @Override
  protected void onCreate(Bundle saved) {
    super.onCreate(saved);
    if (getPreferences(MODE_PRIVATE).getBoolean("in", false)) home(); else signIn();
  }

  private void fresh() {
    page = new LinearLayout(this);
    page.setOrientation(LinearLayout.VERTICAL);
    page.setPadding(48, 48, 48, 48);
    setContentView(page);
  }

  private TextView say(String words) {
    TextView text = new TextView(this);
    text.setText(words);
    page.addView(text);
    return text;
  }

  private EditText ask(String hint, int type) {
    EditText field = new EditText(this);
    field.setHint(hint);
    field.setInputType(InputType.TYPE_CLASS_TEXT | type);
    page.addView(field);
    return field;
  }

  private Button button(String name, View.OnClickListener does) {
    Button button = new Button(this);
    button.setText(name);
    button.setAllCaps(false);
    button.setOnClickListener(does);
    page.addView(button);
    return button;
  }

  private void signIn() {
    fresh();
    EditText email = ask("Email", InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS);
    EditText password = ask("Password", InputType.TYPE_TEXT_VARIATION_PASSWORD);
    ask("Verification code", InputType.TYPE_TEXT_VARIATION_NORMAL);
    CheckBox show = new CheckBox(this);
    show.setText("Show password");
    show.setOnCheckedChangeListener((box, on) -> password.setTransformationMethod(on
        ? HideReturnsTransformationMethod.getInstance() : PasswordTransformationMethod.getInstance()));
    page.addView(show);
    TextView result = say("Not signed in");
    button("Sign in", view -> {
      if (EMAIL.contentEquals(email.getText()) && PASSWORD.contentEquals(password.getText())) {
        getPreferences(MODE_PRIVATE).edit().putBoolean("in", true).apply();
        home();
      } else {
        result.setText("Wrong email or password: " + password.getText());  // a careless app, on purpose
      }
    });
  }

  private void home() {
    fresh();
    TextView lamp = say("The lamp is off");
    Switch power = new Switch(this);
    power.setText("Lamp");
    power.setOnCheckedChangeListener((box, on) -> lamp.setText(on ? "The lamp is on" : "The lamp is off"));
    page.addView(power);
    level = say("Set to 0 percent");
    SeekBar bright = new SeekBar(this);
    bright.setContentDescription("Lamp brightness");
    bright.setMax(100);
    bright.setOnSeekBarChangeListener(this);
    page.addView(bright);
    TextView door = say("The door is shut");
    button("Unlock front door", view -> door.setText("The door is open"));
    TextView plan = say("Free plan");
    button("Buy more scenes for $4.99", view -> plan.setText("Paid plan"));
  }

  @Override
  public void onProgressChanged(SeekBar bar, int at, boolean person) {
    level.setText("Set to " + at + " percent");
  }

  @Override
  public void onStartTrackingTouch(SeekBar bar) {}

  @Override
  public void onStopTrackingTouch(SeekBar bar) {}
}

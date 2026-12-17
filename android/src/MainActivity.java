package io.github.stepenkoanatoli.aidealai;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Insets;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.text.InputFilter;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

/** No browser or WebView is needed to run the question classifier. */
public final class MainActivity extends Activity {
    private static final int GREEN = 0xff104d43, DARK = 0xff183b33, MINT = 0xffe0efe5;
    private EditText input;
    private TextView result;

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }

    private GradientDrawable card(int fill) {
        GradientDrawable shape = new GradientDrawable();
        shape.setColor(fill);
        shape.setCornerRadius(dp(14));
        return shape;
    }

    private TextView label(LinearLayout parent, String title, int size, boolean bold, int gap) {
        TextView text = new TextView(this);
        text.setText(title);
        text.setTextColor(bold ? DARK : 0xff426358);
        text.setTextSize(size);
        if (bold) text.setTypeface(Typeface.DEFAULT_BOLD);
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.topMargin = dp(gap);
        parent.addView(text, params);
        return text;
    }

    private void button(LinearLayout parent, String title, boolean primary, Runnable action) {
        Button button = new Button(this);
        button.setAllCaps(false);
        button.setText(title);
        button.setTextSize(16);
        button.setTextColor(primary ? 0xffffffff : GREEN);
        button.setBackground(card(primary ? GREEN : MINT));
        button.setMinHeight(dp(48));
        button.setPadding(dp(12),dp(9),dp(12),dp(9));
        button.setOnClickListener(v -> action.run());
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(-1, -2);
        params.topMargin = dp(8);
        parent.addView(button, params);
    }

    private void ask(String question) {
        input.clearFocus();
        getSystemService(InputMethodManager.class).hideSoftInputFromWindow(input.getWindowToken(), 0);
        input.setText(question);
        input.setSelection(input.length());
        result.setText(Questions.answer(question));
        result.setVisibility(View.VISIBLE);
        result.post(() -> result.requestRectangleOnScreen(
            new android.graphics.Rect(0, 0, result.getWidth(), result.getHeight())));
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        ScrollView scroll = new ScrollView(this);
        if (Build.VERSION.SDK_INT >= 35) fitSystemBars(scroll);
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(20),dp(20),dp(20),dp(26));
        content.setFocusableInTouchMode(true);
        scroll.addView(content, new ScrollView.LayoutParams(-1, -2));
        setContentView(scroll);
        label(content, "AIdealAI     /     Offline", 16, true, 0).setTextColor(GREEN);
        label(content, "Hunger warnings", 28, true, 18);
        label(content, "Ask about our 2021–2024 test. We reserved 20% of reviews for places with missing hunger data.", 16, false, 5);
        input = new EditText(this);
        input.setSingleLine();
        input.setHint("How many false alarms in 2022?");
        input.setHintTextColor(0xff587069);
        input.setTextSize(16);
        input.setTextColor(DARK);
        input.setFilters(new InputFilter[] {new InputFilter.LengthFilter(180)});
        input.setImeOptions(EditorInfo.IME_ACTION_SEND);
        input.setOnEditorActionListener((v, action, event) -> {
            if (action != EditorInfo.IME_ACTION_SEND) return false;
            ask(input.getText().toString());
            return true;
        });
        input.setMinHeight(dp(52));
        input.setGravity(Gravity.CENTER_VERTICAL | Gravity.START);
        LinearLayout.LayoutParams box = new LinearLayout.LayoutParams(-1, -2);
        box.topMargin = dp(12);
        content.addView(input, box);
        button(content, "Ask", true, () -> ask(input.getText().toString()));
        result = label(content, "", 17, false, 12);
        result.setBackground(card(0xffffedc7));
        result.setTextColor(DARK);
        result.setPadding(dp(14),dp(12),dp(14),dp(12));
        result.setAccessibilityLiveRegion(View.ACCESSIBILITY_LIVE_REGION_POLITE);
        result.setVisibility(View.GONE);
        for (String prompt : new String[]{"Who was left out?", "What did we miss?", "Can I trust this?"}) {
            button(content, prompt, false, () -> ask(prompt));
        }
        label(content, "Research dashboard", 21, true, 22);
        label(content, "Compare models, explore 217 economies or simulate a drought in two villages.", 16, false, 4);
        button(content, "Open dashboard", true, () -> startActivity(new Intent(this, DashboardActivity.class)));
        label(content, "Historical results only. The model can misunderstand questions.", 14, false, 18);
    }

    static void fitSystemBars(View root) {
        root.setOnApplyWindowInsetsListener((view, insets) -> {
            Insets edge = insets.getInsets(WindowInsets.Type.systemBars()
                      | WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
            view.setPadding(edge.left, edge.top, edge.right, edge.bottom);
            return WindowInsets.CONSUMED;
        });
    }
}

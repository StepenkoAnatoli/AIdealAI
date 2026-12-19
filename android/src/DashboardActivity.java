package io.github.stepenkoanatoli.aidealai;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;
import android.window.OnBackInvokedDispatcher;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;

/** All models, controls and measurements share one local document. */
public final class DashboardActivity extends Activity {
    private WebView page;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        FrameLayout root = new FrameLayout(this);
        if (Build.VERSION.SDK_INT >= 35) MainActivity.fitSystemBars(root);
        try {
            page = new WebView(this);
        } catch (RuntimeException unavailable) {
            returnToQuestions();
            return;
        }
        page.setBackgroundColor(0xfff7f7f1);
        root.addView(page, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);

        WebSettings settings = page.getSettings();
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setBlockNetworkLoads(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setJavaScriptEnabled(true);
        page.setWebViewClient(new WebViewClient() {
            @Override public boolean onRenderProcessGone(WebView view, RenderProcessGoneDetail detail) {
                closeWebView();
                returnToQuestions();
                return true;
            }

            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri url = request.getUrl();
                if (request.isForMainFrame() && request.hasGesture() && "https".equals(url.getScheme())) {
                    try {
                        startActivity(new Intent(Intent.ACTION_VIEW, url).addCategory(Intent.CATEGORY_BROWSABLE));
                    } catch (ActivityNotFoundException e) {
                        Toast.makeText(DashboardActivity.this, "No browser installed", Toast.LENGTH_SHORT).show();
                    }
                }
                return true;
            }
        });
        // A normal HTTPS base avoids giving the document access to the filesystem.
        page.loadDataWithBaseURL("https://appassets.androidplatform.net/", readApp(),
                                 "text/html", null, null);
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::goBack);
        }
    }

    private String readApp() {
        try (InputStream input = getAssets().open(getIntent().getBooleanExtra("atlas",false)?"atlas.html":"app.html");
             ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
            return output.toString(StandardCharsets.UTF_8.name());
        } catch (IOException missing) {
            throw new IllegalStateException("Bundled dashboard is unavailable", missing);
        }
    }

    private void goBack() {
        if (page != null) page.evaluateJavascript("!!(window.appBack && window.appBack())", handled -> {
            if (!"true".equals(handled) && !isFinishing()) finish();
        });
    }

    @Override public void onBackPressed() { goBack(); }

    private void returnToQuestions() {
        Toast.makeText(this, "Dashboard unavailable. Try updating Android System WebView. Quick questions still work.",
                       Toast.LENGTH_LONG).show();
        finish();
    }

    private void closeWebView() {
        if (page != null) {
            ((FrameLayout) page.getParent()).removeView(page);
            page.destroy();
            page = null;
        }
    }

    @Override protected void onDestroy() {
        closeWebView();
        super.onDestroy();
    }
}

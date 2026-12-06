package com.acnesia.skyporttycoon;

import android.app.Activity;
import android.graphics.Color;
import android.os.Bundle;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;

public class MainActivity extends Activity {
    private WebView web;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(Color.rgb(241, 247, 245));
        getWindow().setNavigationBarColor(Color.rgb(241, 247, 245));
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR);

        web = new WebView(this);
        web.setBackgroundColor(Color.rgb(241, 247, 245));
        setContentView(web);

        WebView.setWebContentsDebuggingEnabled(false);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(false);
        web.getSettings().setAllowFileAccess(false);
        web.getSettings().setAllowContentAccess(false);
        web.getSettings().setBlockNetworkLoads(true);
        web.setWebChromeClient(new WebChromeClient());
        web.addJavascriptInterface(new GameBridge(), "Skyport");

        final String captureScreen = getIntent().getStringExtra("capture_screen");
        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return true;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                if (captureScreen != null && !captureScreen.isEmpty()) {
                    String argument = JSONObject.quote(captureScreen);
                    view.postDelayed(() -> view.evaluateJavascript(
                            "window.__captureScreen && window.__captureScreen(" + argument + ")", null), 700);
                }
            }
        });
        web.loadDataWithBaseURL(
                "https://appassets.androidplatform.net/",
                readPage(),
                "text/html",
                "UTF-8",
                null);
    }

    private String readPage() {
        try (InputStream input = getAssets().open("index.html");
             ByteArrayOutputStream output = new ByteArrayOutputStream()) {
            byte[] buffer = new byte[8192];
            int count;
            while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
            return new String(output.toByteArray(), StandardCharsets.UTF_8);
        } catch (IOException error) {
            return "<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><body style='font:16px system-ui;padding:24px;color:#173337'>Impossible de charger la partie. Relance Skyport Tycoon.</body>";
        }
    }

    private final class GameBridge {
        @JavascriptInterface
        public String load() {
            return getPreferences(MODE_PRIVATE).getString("game_state", "");
        }

        @JavascriptInterface
        public void save(String value) {
            if (value == null || value.length() > 250_000) return;
            try {
                JSONObject state = new JSONObject(value);
                if (state.length() > 64) return;
                getPreferences(MODE_PRIVATE).edit().putString("game_state", state.toString()).apply();
            } catch (Exception ignored) {
                // Ignore malformed save data and keep the last valid save.
            }
        }
    }

    @Override
    public void onBackPressed() {
        if (web != null) web.evaluateJavascript("window.__handleBack && window.__handleBack()", null);
        else super.onBackPressed();
    }

    @Override
    protected void onPause() {
        if (web != null) web.evaluateJavascript("window.__saveGame && window.__saveGame()", null);
        super.onPause();
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.removeJavascriptInterface("Skyport");
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }
}

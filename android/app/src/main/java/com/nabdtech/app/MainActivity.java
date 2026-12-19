package com.nabdtech.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.content.Intent;
import android.net.Uri;
import android.webkit.*;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.*;

public class MainActivity extends Activity {
    private LinearLayout root;
    private WebView web;
    private ValueCallback<Uri[]> fileCallback;
    private static final String PREFS = "nabdtech_settings";
    private static final String KEY_URL = "server_url";

    private int navy = Color.rgb(10, 18, 48);
    private int card = Color.rgb(22, 34, 76);
    private int cyan = Color.rgb(35, 205, 255);
    private int white = Color.WHITE;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(navy);
        getWindow().setNavigationBarColor(navy);
        showHome();
    }

    private GradientDrawable bg(int color, int strokeColor) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(18));
        if (strokeColor != 0) d.setStroke(dp(1), strokeColor);
        return d;
    }

    private int dp(float v) {
        return (int)(v * getResources().getDisplayMetrics().density + 0.5f);
    }

    private TextView text(String value, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        t.setGravity(Gravity.CENTER);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        t.setPadding(dp(8), dp(6), dp(8), dp(6));
        return t;
    }

    private void showHome() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(18), dp(22), dp(18), dp(24));
        root.setBackgroundColor(navy);
        scroll.addView(root);

        TextView logo = text("💓", 54, white, true);
        root.addView(logo, new LinearLayout.LayoutParams(-1, dp(78)));

        TextView title = text("نبض تك", 30, white, true);
        root.addView(title);
        TextView subtitle = text("NabdTech  •  مساعدك الذكي العربي", 15, cyan, true);
        root.addView(subtitle);
        TextView intro = text("مرحباً بك! اختر الخدمة التي تريدها، ولن نطلب عنوان الحاسوب عند فتح التطبيق.", 15, white, false);
        intro.setPadding(dp(12), dp(18), dp(12), dp(20));
        root.addView(intro);

        addService("💬", "المحادثة الذكية", "اسأل مساعد نبض تك");
        addService("📄", "قراءة ملفات PDF", "قراءة المستندات والبحث فيها");
        addService("🖼️", "تحليل الصور واستخراج النص", "التعرّف الضوئي على النصوص OCR");
        addService("🔎", "البحث داخل الملفات", "اعثر على المعلومات داخل مستنداتك");
        addService("📝", "تلخيص المستندات", "تلخيص المحتوى بصورة واضحة");

        Button connect = new Button(this);
        connect.setText("اتصال بالحاسوب");
        connect.setTextSize(17);
        connect.setTextColor(navy);
        connect.setAllCaps(false);
        connect.setBackground(bg(cyan, 0));
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-1, dp(54));
        cp.setMargins(0, dp(14), 0, dp(8));
        root.addView(connect, cp);
        connect.setOnClickListener(v -> askAddress());

        TextView status = text("الواجهة الرئيسية تعمل دون إدخال IP. خدمات الذكاء الاصطناعي ستحتاج ربط محرك الحاسوب.", 12, 0xFFB9C7E8, false);
        root.addView(status);
        setContentView(scroll);
    }

    private void addService(String emoji, String name, String detail) {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER_VERTICAL);
        box.setPadding(dp(16), dp(10), dp(16), dp(10));
        box.setBackground(bg(card, 0xFF31518D));

        TextView heading = text(emoji + "   " + name, 18, white, true);
        heading.setGravity(Gravity.RIGHT | Gravity.CENTER_VERTICAL);
        TextView sub = text(detail, 13, 0xFFB9C7E8, false);
        sub.setGravity(Gravity.RIGHT | Gravity.CENTER_VERTICAL);
        box.addView(heading);
        box.addView(sub);

        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, dp(82));
        p.setMargins(0, dp(5), 0, dp(5));
        root.addView(box, p);
        box.setOnClickListener(v -> new AlertDialog.Builder(this)
            .setTitle(name)
            .setMessage("تم تجهيز مكان هذه الخدمة في واجهة التطبيق. سيتم تفعيلها عند ربط محرك نبض تك.")
            .setPositiveButton("حسنًا", null)
            .show());
    }

    private void askAddress() {
        EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setHint("مثال: 192.168.1.10");
        input.setTextColor(Color.BLACK);
        String saved = getPreferences(MODE_PRIVATE).getString(KEY_URL, "");
        if (!saved.isEmpty()) input.setText(saved.replace("http://", "").replace(":8501", ""));
        new AlertDialog.Builder(this)
            .setTitle("عنوان الحاسوب")
            .setMessage("أدخل عنوان IP للحاسوب المتصل بنفس شبكة Wi-Fi.")
            .setView(input)
            .setNegativeButton("إلغاء", null)
            .setPositiveButton("اتصال", (d, w) -> {
                String host = input.getText().toString().trim();
                if (host.isEmpty()) {
                    Toast.makeText(this, "أدخل عنوان IP أولاً", Toast.LENGTH_SHORT).show();
                    return;
                }
                String url = host.startsWith("http://") || host.startsWith("https://")
                    ? host : "http://" + host;
                if (!url.matches("^https?://.+:\\d+.*$")) url = url.replaceAll("/+$", "") + ":8501";
                getPreferences(MODE_PRIVATE).edit().putString(KEY_URL, url).apply();
                openWeb(url);
            }).show();
    }

    private void openWeb(String url) {
        web = new WebView(this);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.getSettings().setAllowFileAccess(true);
        web.setWebViewClient(new WebViewClient() {
            @Override public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                if (request.isForMainFrame()) Toast.makeText(MainActivity.this, "تعذر الاتصال بالحاسوب. تأكد من الشبكة وتشغيل نبض تك.", Toast.LENGTH_LONG).show();
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (fileCallback != null) fileCallback.onReceiveValue(null);
                fileCallback = callback;
                Intent intent = new Intent(Intent.ACTION_GET_CONTENT);
                intent.setType("*/*");
                intent.putExtra(Intent.EXTRA_MIME_TYPES, new String[]{"application/pdf", "image/*", "text/plain", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"});
                intent.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
                startActivityForResult(intent, 1);
                return true;
            }
        });
        setContentView(web);
        web.loadUrl(url);
    }

    @Override public void onActivityResult(int requestCode, int resultCode, Intent data) {
        super.onActivityResult(requestCode, resultCode, data);
        if (requestCode != 1 || fileCallback == null) return;
        Uri[] results = null;
        if (resultCode == RESULT_OK && data != null) {
            if (data.getClipData() != null) {
                int count = data.getClipData().getItemCount();
                results = new Uri[count];
                for (int i = 0; i < count; i++) results[i] = data.getClipData().getItemAt(i).getUri();
            } else if (data.getData() != null) results = new Uri[]{data.getData()};
        }
        fileCallback.onReceiveValue(results);
        fileCallback = null;
    }

    @Override public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack();
        else { web = null; showHome(); }
    }
}

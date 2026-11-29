package net.garallah.ews;
import android.app.Activity;
import android.os.Bundle;
import android.net.Uri;
import android.content.Intent;
import android.view.View;
import android.widget.*;

public class Main extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setLayoutDirection(View.LAYOUT_DIRECTION_RTL);
        int pad = (int)(20 * getResources().getDisplayMetrics().density);
        layout.setPadding(pad, pad, pad, pad);
        TextView hint = new TextView(this);
        hint.setText("أدخل رابط HTTPS الخاص بخادم جامعتك. يفتح النظام في متصفح الهاتف.");
        layout.addView(hint);
        EditText address = new EditText(this);
        address.setSingleLine(true);
        address.setInputType(17);
        address.setHint("https://");
        address.setText(getPreferences(0).getString("url", ""));
        layout.addView(address);
        Button open = new Button(this);
        open.setText("فتح نظام الإنذار المبكر");
        layout.addView(open);
        TextView credits = new TextView(this);
        credits.setText("تم تصميم وتطوير هذا النظام بواسطة المبرمج جارالله ابن ياسر الشامي والمبرمج علي منير عبدالمغني");
        layout.addView(credits);
        open.setOnClickListener(v -> {
            Uri uri = Uri.parse(address.getText().toString().trim());
            if (!"https".equalsIgnoreCase(uri.getScheme()) || uri.getHost() == null || uri.getUserInfo() != null) {
                address.setError("أدخل رابط HTTPS صالحًا");
                return;
            }
            try {
                startActivity(new Intent(Intent.ACTION_VIEW, uri));
                getPreferences(0).edit().putString("url", uri.toString()).apply();
            } catch (android.content.ActivityNotFoundException e) {
                Toast.makeText(this,"ثبّت متصفحًا لفتح النظام",Toast.LENGTH_LONG).show();
            }
        });
        setContentView(layout);
    }
}
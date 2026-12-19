تحديث واجهة تطبيق نبض تك
1) فك ضغط هذا الملف داخل مجلد مشروع NabdTech مع اختيار دمج/استبدال الملفات.
2) في Termux نفّذ:
   cd ~/NabdTech
   git add android
   git commit -m "Add NabdTech home screen and app icon"
   git push origin main
3) افتح GitHub > Actions وانتظر نجاح Build NabdTech APK.
4) افتح أحدث عملية ناجحة، ثم Artifacts > NabdTech-APK لتنزيل APK.
ملاحظة: الواجهة الرئيسية والأيقونة جاهزتان. أزرار الخدمات ظاهرة لكن تفعيل محركاتها يحتاج ربطها لاحقاً؛ زر اتصال بالحاسوب يفتح واجهة Streamlit الحالية.

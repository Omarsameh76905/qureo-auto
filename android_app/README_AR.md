# Qureo — نسخة تجهيز وحماية Android

هذه الحزمة تحافظ على واجهة Kivy ومحرك الحل. عند تشغيل سكربت البناء، يقوم PyArmor بإنشاء نسخة مشوشة/محميّة من ملفات Python ومكتبة Runtime مخصصة لـ Android، ثم يستخدم Buildozer مجلد `protected/` فقط في بناء APK.

## قبل البناء

1. أنشئ توكنين جديدين من BotFather؛ لا تستخدم التوكنات القديمة التي ظهرت في ملفات المشروع السابقة.
2. افتح `qcore/private_secrets.py` وضع التوكن الأساسي في `BOT_TOKEN` وتوكن الإشعارات في `LOG_BOT_TOKEN`، وضع رقم المحادثة في `LOG_TARGET_ID`.
3. لا ترسل ملف `private_secrets.py` لأي شخص. بعد البناء، احتفظ بنسخة آمنة منه.

**الخصوصية:** تم حذف إرسال كلمة مرور الطالب إلى بوت الإشعارات. البوت الثانوي يستقبل حالة عامة فقط، من دون كود الطالب أو كلمة مروره. كلمة المرور تُستخدم لتسجيل الدخول إلى منصة Qureo عبر محرك الحل.

## البناء على Linux أو WSL

افتح الطرفية داخل مجلد المشروع ثم نفّذ:

```bash
chmod +x build_protected.sh
./build_protected.sh
```

سيُنشأ مجلد `protected/`، ثم يبدأ Buildozer بناء التطبيق. ستجد APK داخل `bin/` عند نجاح البناء.

يمكنك أيضًا تشغيل الخطوات يدويًا:

```bash
python3 -m pip install -r requirements-build.txt
pyarmor gen -r --private --obf-module 1 --obf-code 2 \
  --platform android.aarch64 --platform android.armv7 \
  -O protected qcore
cp main.py protected/main.py
buildozer -v android debug
```

## ملاحظات مهمة

- الحماية هنا Obfuscation مع Runtime أصلي مناسب لمعمارية Android، وليست تشفيرًا يستحيل عكسه. أي كود يعمل على جهاز المستخدم يمكن تحليله بدرجات متفاوتة.
- لا تضف `qcore/` كمجلد مصدر إلى Buildozer. ملف `buildozer.spec` مضبوط ليضمّن `protected/` فقط.
- أول بناء قد يستغرق وقتًا لأنه ينزّل Android SDK وNDK وأدوات البناء.
- PyArmor يحتاج اتصالًا بالإنترنت أثناء تثبيته وتجهيز Runtime الخاص بـ Android.
- Buildozer يعمل على Linux أو macOS؛ على Windows استخدم WSL.

# Qureo — بناء APK محمي عبر GitHub Actions

هذا المشروع مُجهّز لبناء APK على GitHub Actions. عند تشغيل الـ workflow يقوم GitHub بإنشاء ملف إعدادات سري مؤقت من Repository Secrets، ثم يشغّل PyArmor لحماية ملفات Python وBuildozer لإنتاج APK.

## 1) ارفع المشروع إلى GitHub

1. أنشئ Repository جديدًا.
2. ارفع كل محتويات هذا المجلد إلى الفرع `main`.
3. لا ترفع أي ملف يحتوي على توكنات حقيقية. ملف `qcore/private_secrets.py` الموجود هنا يحتوي على قيم تجريبية فقط.

## 2) أضف أسرار Telegram إلى GitHub

من صفحة المستودع افتح:

`Settings → Secrets and variables → Actions → New repository secret`

أضف الأسرار التالية بالأسماء نفسها:

| Secret name | القيمة |
|---|---|
| `BOT_TOKEN` | توكن البوت الأساسي الجديد من BotFather |
| `LOG_BOT_TOKEN` | توكن بوت الإشعارات الجديد من BotFather |
| `LOG_TARGET_ID` | رقم محادثة/حساب الإشعارات |

لا تضع التوكنات داخل ملفات المشروع أو في GitHub Actions YAML. GitHub يمررها أثناء البناء فقط، ثم يتم تضمينها داخل التطبيق المحمي؛ لذلك لا تعتبر APK مكانًا آمنًا لإخفاء سر طويل الأجل.

## 3) شغّل البناء

1. افتح تبويب `Actions` في المستودع.
2. اختر `Build Qureo Android APK`.
3. اضغط `Run workflow` ثم `Run workflow` مرة أخرى.
4. انتظر انتهاء المهمة بنجاح.
5. افتح نتيجة التشغيل، وانزل إلى `Artifacts`، ثم نزّل `Qureo-Android-APK`.

يمكن أيضًا تشغيل البناء تلقائيًا عند كل `push` إلى `main` أو `master`، أو عند دفع Tag يبدأ بـ `v`.

## 4) بناء محلي اختياري

على Linux أو WSL، ضع القيم الحالية في `qcore/private_secrets.py` محليًا ثم نفّذ:

```bash
chmod +x build_protected.sh
./build_protected.sh
```

سيظهر APK في `bin/`.

## ملاحظات

- أول بناء قد يستغرق وقتًا طويلًا لأنه ينزّل Android SDK وNDK وأدوات البناء.
- الحماية باستخدام PyArmor هي Obfuscation مع Runtime مناسب لـ Android وليست تشفيرًا يستحيل عكسه.
- تم ضبط Buildozer ليضمّن مجلد `protected/` فقط بعد تشغيل PyArmor.
- لا ترفع مجلدات `protected/` أو `bin/` أو `.buildozer/` إلى Git؛ وهي مستثناة في `.gitignore`.
- التوكنات القديمة التي ظهرت في ملفات سابقة يجب إلغاؤها من BotFather وإنشاء توكنات جديدة قبل الاستخدام.

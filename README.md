# BySltan · Homebrew

[العربية](#arabic) · [English](#english) · [packages.json](packages.json) · [GitHub Actions](https://github.com/iSltanX/homebrew-tap/actions/workflows/tap.yml)

<a id="arabic"></a>
<div dir="rtl" lang="ar">

## تطبيقات BySltan على macOS

هذه قناة Homebrew الرسمية لتطبيقات BySltan وأداة تسطير. ينزّل Homebrew الإصدار المستقر من مستودع التطبيق مباشرةً ويتحقّق من بصمة الملف قبل تثبيته.

### التثبيت

بعد [تثبيت Homebrew](https://brew.sh/)، أضف القناة مرة واحدة. اختر بعدها أمر التثبيت الذي يناسبك من الجدول.

<div dir="ltr">

```sh
brew tap isltanx/tap
```

</div>

| التطبيق | الاستخدام | المعالج | أدنى إصدار macOS | أمر التثبيت |
| --- | --- | --- | --- | --- |
| [رفّ · Raff](https://github.com/iSltanX/Raff/releases/latest) | البحث في سجل الحافظة وتثبيت العناصر | Apple Silicon | 12 | `brew install --cask isltanx/tap/raff` |
| [نَسَق · Nasq](https://github.com/iSltanX/Nasq/releases/latest) | تنسيق النص العربي واختصاره للنشر | Apple Silicon | 11 | `brew install --cask isltanx/tap/nasq` |
| [بدّل · Baddel](https://github.com/iSltanX/Baddel/releases/latest) | تصحيح الكتابة بتخطيط لوحة المفاتيح الخطأ | Apple Silicon وIntel | 13 | `brew install --cask isltanx/tap/baddel` |
| [Luma](https://github.com/iSltanX/Luma/releases/latest) | كتابة النصوص العربية في محرر هادئ | Apple Silicon وIntel | 13 | `brew install --cask isltanx/tap/luma` |
| [نَفِّذ · Naffith](https://github.com/iSltanX/naffith/releases/latest) | معاينة أوامر النظام وتشغيلها من واجهة عربية | Apple Silicon | 12 | `brew install --cask isltanx/tap/naffith` |
| [عِيَار · AYAR](https://github.com/iSltanX/AYAR/releases/latest) | فحص جودة الشيفرة والتحقق من الإصلاحات | Apple Silicon | 13 | `brew install --cask isltanx/tap/ayar` |
| [تسطير · Tastir](https://github.com/iSltanX/tastir/releases/latest) | قياس الطباعة وفحص تخطيط الصفحات من الطرفية | Apple Silicon | 11 | `brew install isltanx/tap/tastir` |

تدل أرقام النظام على الحد الأدنى الذي تعلنه الملفات المنشورة. راجع أيضًا [متطلبات Homebrew](https://docs.brew.sh/Installation#macos-requirements). ستجد نَسَق باسم `Nasaq.app` ونَفِّذ باسم `نَفِّذ.app`. تثبّت صيغة تسطير أداة الطرفية فقط. يحتاج قياس صفحات الويب إلى [المسبار وChromium](https://github.com/iSltanX/tastir#readme).

### قبل أول تشغيل

تستخدم التطبيقات الحالية تواقيع محلية أو ذاتية. قد يمنع Gatekeeper فتحها حتى بعد نجاح التثبيت. تؤكد بصمة SHA-256 مطابقة الملف للإصدار المنشور، ويبقى قرار السماح بالتشغيل للنظام. حافظ على إعدادات الحماية وراجع [إرشادات Apple](https://support.apple.com/ar-sa/102445) إذا ظهر تنبيه.

إذا وجدت نسخة مثبتة يدويًا في مجلد التطبيقات، تحقّق منها وخذ نسخة احتياطية من بياناتك قبل الانتقال إلى Homebrew. لا تفرض استبدالها.

### التحديث والإزالة

أغلق التطبيق أولًا. يحدّث الأمر الأول فهرس Homebrew، ثم يمكنك تحديث الحزمة بالاسم، حتى لو كان للتطبيق محدّث داخلي.

<div dir="ltr">

```sh
brew update
brew upgrade --cask isltanx/tap/raff
brew upgrade isltanx/tap/tastir
```

</div>

لإزالة التطبيق أو أداة الطرفية، استخدم الأمر المناسب. لا تطلب تعريفات القناة حذف المستندات أو التفضيلات أو بيانات سلسلة المفاتيح.

<div dir="ltr">

```sh
brew uninstall --cask isltanx/tap/raff
brew uninstall isltanx/tap/tastir
```

</div>

### كيف تصل الإصدارات الجديدة؟

تفحص القناة الإصدارات المستقرة كل ست ساعات. يمرّ كل تحديث بفحص البصمة والتوقيع وبيانات الحزمة، ثم باختبار التثبيت والإزالة على macOS. يحدّث النشر تعريفات القناة فقط. تبقى ترقية التطبيقات على جهازك بيدك.

[دليل إضافة تطبيق وصيانة القناة](CONTRIBUTING.md#arabic)

</div>

---

<a id="english"></a>

## BySltan apps for macOS

The official Homebrew tap for BySltan apps and the Tastir CLI. Homebrew downloads each stable release directly from its GitHub repository and checks its SHA-256 digest before installation.

### Install

[Install Homebrew](https://brew.sh/), add this tap once, then pick a package below.

```sh
brew tap isltanx/tap
```

| Package | Purpose | Processor | Minimum macOS | Install |
| --- | --- | --- | --- | --- |
| [Raff](https://github.com/iSltanX/Raff/releases/latest) | Search and pin clipboard history | Apple Silicon | 12 | `brew install --cask isltanx/tap/raff` |
| [Nasq](https://github.com/iSltanX/Nasq/releases/latest) | Format and shorten Arabic text | Apple Silicon | 11 | `brew install --cask isltanx/tap/nasq` |
| [Baddel](https://github.com/iSltanX/Baddel/releases/latest) | Fix text typed with the wrong keyboard layout | Apple Silicon and Intel | 13 | `brew install --cask isltanx/tap/baddel` |
| [Luma](https://github.com/iSltanX/Luma/releases/latest) | Write in a distraction-free Arabic editor | Apple Silicon and Intel | 13 | `brew install --cask isltanx/tap/luma` |
| [Naffith](https://github.com/iSltanX/naffith/releases/latest) | Preview and run command-line tasks in Arabic | Apple Silicon | 12 | `brew install --cask isltanx/tap/naffith` |
| [AYAR](https://github.com/iSltanX/AYAR/releases/latest) | Check code quality and verify fixes | Apple Silicon | 13 | `brew install --cask isltanx/tap/ayar` |
| [Tastir](https://github.com/iSltanX/tastir/releases/latest) | Measure typography and check layout contracts | Apple Silicon | 11 | `brew install isltanx/tap/tastir` |

The minimums come from the release binaries and app metadata. Check [Homebrew’s requirements](https://docs.brew.sh/Installation#macos-requirements) for your system too. Nasq installs as `Nasaq.app` and Naffith as `نَفِّذ.app`. The Tastir formula installs the CLI. Measuring web pages also requires [the probe and Chromium](https://github.com/iSltanX/tastir#readme).

### Before first launch

The current apps use local or self-signed signatures. Gatekeeper may block first launch after a successful installation. SHA-256 verifies the downloaded bytes against the release. macOS decides whether the app can run. Keep system protections enabled and follow [Apple’s guidance](https://support.apple.com/en-us/102445) if you see a warning.

If you previously installed an app manually, check the existing copy and back up its data before switching to Homebrew. Avoid forcing a replacement.

### Upgrade or remove

Quit the app first. Refresh the tap, then name the package explicitly to include [apps with built-in updaters](https://docs.brew.sh/FAQ).

```sh
brew update
brew upgrade --cask isltanx/tap/raff
brew upgrade isltanx/tap/tastir
```

Use the appropriate command to uninstall. These definitions leave documents, preferences and Keychain entries alone.

```sh
brew uninstall --cask isltanx/tap/raff
brew uninstall isltanx/tap/tastir
```

### Release updates

The tap checks stable releases every six hours. Updates must pass checksum, signature and package metadata checks, followed by installation and removal tests on macOS. Publishing updates the tap definitions. You control upgrades on your Mac.

[Add an app or maintain the tap](CONTRIBUTING.md#english)

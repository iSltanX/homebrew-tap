# صيانة القناة · Maintaining the tap

[العربية](#arabic) · [English](#english)

<a id="arabic"></a>
<div dir="rtl" lang="ar">

## إضافة تطبيق

يحدّد [سجل الحزم](packages.json) ما توزّعه القناة. لا يضيف المحدّث مستودعات جديدة تلقائيًا. ابدأ بعد اكتمال التطبيق ونشر إصدار مستقر للعامة بوسم `vX.Y.Z` وملف macOS قابل للتنزيل.

1. على جهاز Mac، ثبّت أدوات سطر أوامر Xcode وHomebrew وPython ‏3.9 أو أحدث و[GitHub CLI](https://cli.github.com/). سجّل الدخول عبر `gh auth login` إن لزم.
2. افحص الإصدار بالأمر أدناه، واستبدل `Raff` باسم المستودع. اختر ملف `.dmg` أو `.zip` المخصّص للتثبيت. نزّله وقارن نتيجة `shasum -a 256` ببصمة GitHub قبل فحصه.

<div dir="ltr">

```sh
gh api repos/iSltanX/Raff/releases/latest \
  --jq '{tag_name, draft, prerelease, assets: [.assets[] | {name, digest, browser_download_url}]}'
```

</div>

3. انسخ مدخلًا مشابهًا في `packages.json` وغيّر المفتاح إلى اسم قصير بأحرف لاتينية صغيرة. سجّل اسم المستودع بحالته الأصلية، واسم الملف في `asset` مع استبدال رقم الإصدار بـ`{version}`. اكتب `version` دون `v` و`sha256` دون `sha256:`. أضف `checksums` إذا نُشر ملف بصمات، و`auto_updates` إذا كان التطبيق يحدّث نفسه.
4. افحص الحزمة دون تشغيلها. سجّل اسم `.app` حرفيًا ومعرّف `CFBundleIdentifier` من `Contents/Info.plist`. اقرأ `CFBundleExecutable` وافحص الملف داخل `Contents/MacOS` باستخدام `lipo -archs` و`otool -arch all -l`. استخدم `arm64` أو `universal`، وسجّل الحد الأعلى بين `LSMinimumSystemVersion` و`minos`. إذا اختلفت المتطلبات بين المعالجات، حدّث منطق الفحص والتوليد واختباراته قبل إضافة التطبيق.
5. شغّل الأوامر التالية من جذر المستودع. راجع الفروق وحدّث جدولَي التثبيت في [الدليل](README.md)، ثم افتح طلب مراجعة. قد يحدّث `--update` حزمًا أخرى أيضًا.

<div dir="ltr">

```sh
python3 -B scripts/update.py --update
python3 -B scripts/update.py --check
python3 -B -m unittest discover -s tests -v
python3 -B scripts/update.py --verify
git status --short
git diff
```

</div>

تولّد [قوالب Ruby](scripts/definitions.py) ملفات `Casks/` و`Formula/`. عدّل القالب واختباراته عند الحاجة إلى تنسيق ملف جديد. لأداة طرفية، راجع مدخل `tastir` وبنية أرشيفه وتراخيصه واختبار الأمر. جرّب التثبيت والترقية من إصدار سابق والإزالة في بيئة منفصلة. حافظ على الحجر الأمني وبيانات المستخدم.

## التحقق والنشر

يفحص [سير العمل](.github/workflows/tap.yml) الإصدارات المسجّلة في طلبات المراجعة وعند الدفع إلى `main`. يجلب أحدث الإصدارات المستقرة في الدقيقة 17 من الساعات 00 و06 و12 و18 بالتوقيت العالمي، أو عند اختيار **Actions → Homebrew tap → Run workflow**. يعرض `--check` الاختلافات دون اتصال، ويتحقق `--verify` من الملفات المسجّلة دون تعديلها.

يفشل التحديث كله إذا فقد ملف أو تغيّرت بصمة إصدار قائم أو تراجع رقم الإصدار أو اختلفت هوية الحزمة أو متطلباتها. راجع الإصدار الأصلي عند الفشل. إذا تغيّر الملف، انشر إصدارًا جديدًا بدل تعديل البصمة للوسم نفسه.

يقتصر النشر على التشغيل المجدول أو اليدوي على `main`. يُختبر تثبيت الحزم المتوافقة وإزالتها على Apple Silicon وIntel. إذا لم يجد الفحص المجدول إصدارًا جديدًا، يتوقف بعد التحقق من الملفات. بعد نجاح الاختبارات تعيد مهمة منفصلة توليد التعريفات من الإصدارات والبصمات فقط. تقارن شجرة Git كاملة وتدفع التغييرات إذا تطابقت. إذا سبقها تعديل للفرع، يرفض Git الدفع. أعد التشغيل على أحدث نسخة.

</div>

---

<a id="english"></a>

## Add an app

[packages.json](packages.json) is the complete distribution list. New repositories are never enrolled automatically. Start with a finished app and a public stable `vX.Y.Z` release with a downloadable Mac build.

1. Use macOS with Xcode Command Line Tools, Homebrew, Python 3.9+ and the [GitHub CLI](https://cli.github.com/). Run `gh auth login` if necessary.
2. Replace `Raff` with the repository name in the release query above. Download the installer DMG or ZIP and compare `shasum -a 256` with the GitHub digest before inspecting it.
3. Copy a similar entry in `packages.json`, using a lowercase token. Preserve repository and filename case. Replace the version in `asset` with `{version}`. Omit the `v` prefix in `version` and the `sha256:` prefix in `sha256`. Set `checksums` when a checksum list is published and `auto_updates` for a built-in updater.
4. Without launching the app, record its exact `.app` name and `CFBundleIdentifier` from `Contents/Info.plist`. Inspect `Contents/MacOS/<CFBundleExecutable>` with `lipo -archs` and `otool -arch all -l`. Use `arm64` or `universal`. The effective macOS minimum is the higher of `LSMinimumSystemVersion` and Mach-O `minos`. Extend the checks and generator first if the CPU slices require different versions.
5. Run the commands below. Review every change, including unrelated release bumps, update both [installation tables](README.md) and open a pull request.

```sh
python3 -B scripts/update.py --update
python3 -B scripts/update.py --check
python3 -B -m unittest discover -s tests -v
python3 -B scripts/update.py --verify
git status --short
git diff
```

[Ruby templates](scripts/definitions.py) generate `Casks/` and `Formula/`. Extend the templates and tests for new packaging formats. For a CLI, review the `tastir` entry, archive layout, license files and command test. Test installation, an upgrade from an older release when available, and removal in isolation. Keep quarantine and user data intact.

## Verification and publication

The [workflow](.github/workflows/tap.yml) verifies pinned releases on pull requests and pushes to `main`. It checks the latest stable versions at 00:17, 06:17, 12:17 and 18:17 UTC or via **Actions → Homebrew tap → Run workflow**. Use `--check` offline to detect definition drift. Use `--verify` to inspect published assets without writing files.

A missing asset, changed digest at an existing version, downgrade, unexpected app identity or changed system requirement fails the entire update. Investigate the upstream release. Publish a new version for changed bytes.

Only scheduled and manual runs on `main` can publish. The workflow installs and removes compatible packages on both Apple Silicon and Intel. An unchanged scheduled run stops after verification. Once the tests pass, a separate job regenerates definitions from version and digest pairs, compares the full Git tree and pushes a fast-forward commit if anything changed. If the branch advanced during testing, rerun against the new head.

# Chrome Web Store — Xəttat listing pack

Everything to paste into the Developer Dashboard (https://chrome.google.com/webstore/devconsole).
Upload: `dist/xettat-chrome-1.0.0.zip` (built by `python scripts/build_store_package.py`).

## Store listing

**Name** (from manifest): Xəttat — Azərbaycan hərfləri

**Summary / short description** (≤ 132, from manifest):
İngilis klaviaturası ilə yazılmış mətni düzgün Azərbaycan yazısına çevirir: seher → səhər. Oflayn işləyir.

**Category:** Productivity → Tools (Məhsuldarlıq → Alətlər)
**Language:** Azerbaijani (Azərbaycan dili)

**Detailed description (AZ, primary):**

Azərbaycan hərfləri klaviaturada çətin yerdədir, ona görə çoxumuz ingilis klaviaturası ilə yazırıq: «seher», «gorusek», «cay icek». Xəttat belə yazılmış mətni bir qısayolla düzgün Azərbaycan yazısına çevirir.

• Cümlənin mənasına baxır: «seher» həm «səhər», həm «şəhər» ola bilər, «uc» həm «uc», həm «üç». Xəttat kontekstə görə düzgününü seçir.
• Necə yazırsınızsa, başa düşür: e, s, c ilə də, sh, ch, gh ilə də, ə yerinə a ilə də.
• Düzgün yazdığınız hərflərə, ingiliscə sözlərə, linklərə, e-poçtlara, @adlara və #heşteqlərə toxunmur.
• Məxfi: model brauzerinizin içində işləyir. Mətniniz heç yerə göndərilmir, internet olmadan da işləyir.
• Yüngül: cəmi ~5 MB, cümləni millisaniyələr içində düzəldir.

İstifadə:
1. İstənilən saytda mətn sahəsinə yazın.
2. Ctrl + Shift + Space basın və ya sağ klik → «Xəttat ilə düzəlt». Mətnin bir hissəsini seçsəniz, yalnız o hissə düzəlir.
3. Və ya Xəttat ikonuna basın, mətni yapışdırın, «Düzəlt».

Xəttat Deep Learning kursunun final layihəsi kimi hazırlanıb (Team 14, 2026). Model Azərbaycan Vikipediyası, veb mətnləri və subtitrlər üzərində öyrədilib; real istifadəçi mətnində sözlərin ~98.6%-ni düzgün bərpa edir. Açıq mənbə: https://github.com/Hasanov57/Xettat

**Detailed description (EN, add as a second language if desired):**

Azerbaijani letters (ə, ı, ö, ü, ç, ş, ğ) are hard to reach on most keyboards, so many people type with plain English letters. Xəttat restores correct Azerbaijani spelling with one shortcut.

• Context-aware: “seher” can be “səhər” (morning) or “şəhər” (city) — Xəttat picks the right one from the sentence.
• Understands how people actually type: e/s/c, sh/ch/gh, and a for ə.
• Leaves correctly typed letters, English words, links, e-mails, @mentions and #hashtags untouched.
• Private: the model runs inside your browser. Your text never leaves your computer; works offline.
• Lightweight: ~5 MB, restores a sentence in milliseconds.

Use Ctrl+Shift+Space or right-click → “Xəttat ilə düzəlt” in any text field, or paste text into the popup.
Open source: https://github.com/Hasanov57/Xettat

**Graphics** (folder `store/`):
- Icon 128×128: `extension/icons/icon128.png`
- Screenshots 1280×800: `store/screenshot-1.png` … `screenshot-4.png`
- Small promo tile 440×280: `store/promo-small-440x280.png`

**Official URL / Homepage:** https://github.com/Hasanov57/Xettat (replace with the website once deployed)
**Support URL:** https://github.com/Hasanov57/Xettat/issues

## Privacy practices tab

**Single purpose description:**
Xəttat restores Azerbaijani letters (ə, ı, ö, ü, ç, ş, ğ) in text the user typed with an English keyboard, in the text field the user is editing or in its popup.

**Permission justifications:**
- `activeTab`: to read and replace the text in the field the user is editing on the current tab, only after the user presses the shortcut or uses the context-menu item.
- `scripting`: to inject the small script that reads the focused text field / selection and writes the restored text back, on user action only.
- `contextMenus`: to add the “Xəttat ilə düzəlt” item to the right-click menu for editable fields and selections.
- `offscreen`: to run the bundled restoration model (WebAssembly) in an offscreen document, so text is processed locally and never sent anywhere.
- `storage`: to pass text to the popup (session storage, cleared immediately) when a page cannot be edited in place.

**Remote code:** No, I am not using remote code. (All JavaScript and WebAssembly are bundled in the package.)

**Data usage** — check none of the data types. Certify:
- I do not sell or transfer user data to third parties.
- I do not use or transfer user data for purposes unrelated to the item’s single purpose.
- I do not use or transfer user data to determine creditworthiness or for lending purposes.

**Privacy policy URL:** https://github.com/Hasanov57/Xettat/blob/main/PRIVACY.md

## Distribution

- Visibility: **Unlisted** for the course demo and testers (only people with the link can install), switch to Public later.
- Regions: All regions (or Azerbaijan only).

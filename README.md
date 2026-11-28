<p align="center">
  <img src="Assets/Current/insight_app_512.png" width="160" height="160" alt="INSIGHT Font Suite Logo" />
</p>

<h1 align="center">INSIGHT Font Suite</h1>

<p align="center">
  <strong>The Ultimate 1-Click Font Restoration & Typography Management Suite for Windows 10 & 11</strong>
</p>

<p align="center">
  <a href="https://github.com/alarifi/insight-font-suite/releases/download/v2.0.0/Insight_Font_Suite.exe">
    <img src="https://img.shields.io/badge/Download-Insight__Font__Suite.exe%20(93.5%20MB)-success?style=for-the-badge&logo=windows&logoColor=white" alt="Download EXE" />
  </a>
  <a href="https://github.com/alarifi/insight-font-suite/stargazers">
    <img src="https://img.shields.io/badge/%E2%AD%90%20Rate%20Us-5%20Stars%20%E2%98%85%E2%98%85%E2%98%85%E2%98%85%E2%98%85-yellow?style=for-the-badge" alt="Rate 5 Stars" />
  </a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Platform" />
  <img src="https://img.shields.io/badge/Curated%20Fonts-2%2C316%20Faces-2ea44f" alt="Fonts Count" />
  <img src="https://img.shields.io/badge/Installer%20Size-93.57%20MB-blue" alt="Installer Size" />
  <img src="https://img.shields.io/badge/Build%20Toolchain-Inno%20Setup%207.1.1-orange" alt="Inno Setup" />
  <img src="https://img.shields.io/badge/Pipeline-Python%203.14-3776AB?logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Compression-Solid%20LZMA2%20Ultra64-informational" alt="Compression" />
  <img src="https://img.shields.io/badge/Zero--Reboot-WM__FONTCHANGE%20Timeout-brightgreen" alt="Zero-Reboot" />
  <img src="https://img.shields.io/badge/Integrity-SHA--256%20Verified-blueviolet" alt="SHA-256" />
</p>

---

## 🌟 About INSIGHT Font Suite / عن البرنامج ولماذا تحتاجه؟

<p align="center">
  <img src="Assets/Current/Insight Font Suite Box.png" width="280" alt="INSIGHT Font Suite Box Artwork" />
</p>

### 💡 Why INSIGHT Font Suite? / لماذا تم تصميم هذا البرنامج؟
Ever reinstalled Windows or bought a new PC only to find that all your Photoshop, Word, Premiere, and design projects have **missing font errors**? Manually hunting down, downloading, and installing thousands of fonts is tedious, slow, and often breaks system files with conflicts.

**INSIGHT Font Suite** solves this forever. In just **one single click**, it intelligently inspects your Windows environment, skips fonts already installed, protects core Windows system typography, and restores a massive curated library of **2,316 premium fonts** directly into Windows in under 60 seconds — **with ZERO system reboots required!**

هل قمت يوماً بفرمتة جهازك أو شراء كمبيوتر جديد وتفاجأت باختفاء خطوطك المفضلة وتعطل تصاميمك في الفوتوشوب وأوفيس؟  
حزمة **INSIGHT Font Suite** صُممت خصيصاً لتنهي هذا العناء للأبد! بنقرة واحدة وفي أقل من دقيقة، يقوم البرنامج بفحص جهازك بذكاء، وحماية خطوط الويندوز الأصلية، وتثبيت **2,316 خطاً احترافياً** منتقى بعناية (عربي وإنجليزي وخطوط كلاسيكية وزخرفية) وتفعيلها فوراً دون الحاجة لإعادة تشغيل الكمبيوتر.

---

## ⭐⭐⭐⭐⭐ Rate Us 5 Stars / ادعمنا بتقييم 5 نجوم!

If **INSIGHT Font Suite** saved your time, restored your creative workflow, or made your typography setup effortless, please support the project by giving us a **5-Star Rating (Star ⭐)** right here on GitHub!

> ### 🌟 **هل أعجبك البرنامج وسهّل عملك؟**
> **فضلاً وليس أمراً:** ادعمنا بالضغط على زر **Star (⭐)** في أعلى يمين صفحة المستودع لدعم استمرار التحديثات ووصول البرنامج لجميع المصممين والمطورين!  
> ⭐⭐⭐⭐⭐ **تقييمك بخمس نجوم يعني لنا الكثير ويدفعنا لتقديم المزيد دائماً!**

---

## 📸 Interface Preview / لقطات واجهة البرنامج

<p align="center">
  <img src="Docs/Screenshots/01_Welcome_Page.jpg" width="48%" alt="Welcome Page" />
  <img src="Docs/Screenshots/02_Environment_PreScan.png" width="48%" alt="Pre-Scan Analysis" />
</p>
<p align="center">
  <img src="Docs/Screenshots/03_Installing_Progress.png" width="48%" alt="Dynamic Installation Progress" />
  <img src="Docs/Screenshots/04_Restoration_Summary.jpg" width="48%" alt="Restoration Summary" />
</p>

---

## ✨ Key Features / المميزات الرئيسية

* **Curated & Hardened Payload:** Bundles **2,316 verified fonts** (Arabic calligraphy, modern sans, serif, display, programming fonts, excluding pre-installed OS/Office stock fonts and duplicate formats).
* **Non-Destructive & Safe (`onlyifdoesntexist`):** Existing system fonts and Microsoft Office fonts are strictly preserved. Never overwrites or corrupts system typography.
* **Exact Binary Deduplication:** Automatically scans for and eliminates 100% identical redundant copies across font directories using SHA-256 binary hashing.
* **Intelligent Canonical Renaming:** Transparently extracts embedded TrueType/OpenType metadata (`name` table) to rename obscure cache-busted web hashes (e.g. KaTeX, SF Pro) and MS-DOS 8.3 legacy names to their official, readable typographic names.
* **Windows Core OS Protection:** Recognizes and protects 125 core Windows operating system font families from payload collision or unintended shadowing.
* **Zero-Reboot Dynamic Registration:** Restores and registers fonts immediately into the Windows GDI and DirectWrite subsystem using bounded `SendMessageTimeoutW(HWND_BROADCAST, WM_FONTCHANGE, ...)` to prevent OS broadcast deadlocks.
* **Ultra-Compact Single Installer:** Highly compressed down to **93.57 MB** (Solid LZMA2 Ultra64) for lightning-fast downloads and portable USB usage.
* **Forensic Metadata Reconciliation:** Fully audited font structures (OS/2 tables, post tables, Cmap platforms, and full font family variations).
* **High-Res Modern UI:** Custom high-DPI installer interface featuring Fluent Design elements and high-definition imagery.

---

## 🏗️ Architecture & Pipeline / المعمارية وخط الإنتاج

```text
E:\PortableApps\insight software\تبيت خطوط انسايت\
├── Archive\                # Safely isolated non-payload fonts and redundant formats
│   ├── Windows_and_Office_Stock_Fonts\ # 426 pre-installed OS/Office fonts
│   ├── Duplicate_OTF_Format\           # 873 duplicate OTF copies (TTF kept)
│   ├── WhatsApp_Emoji\                 # 5 color emoji font assets
│   └── Windows_Boot_Fonts\             # 13 internal boot fonts
├── Assets\                 # Branding assets
│   ├── Current\            # Active high-res icons and wizard artwork
│   │   ├── insight_app_256.ico              # Multi-res Windows application icon
│   │   ├── insight_app_512.png              # 512x512 Transparent Master PNG
│   │   ├── Insight Font Suite Box.png       # 3D Product Box Artwork
│   │   ├── insight_side_164x314.bmp         # Inno Setup wizard banner
│   │   └── insight_header_full_150x57.bmp   # Inno Setup wizard header
│   └── Calligraphy_Images\ # High-resolution historical calligraphy references
├── Build\                  # Staging area for validated payloads & manifest
│   ├── FontPayload\        # Auto-staged clean payload (2,316 fonts)
│   ├── font-manifest.json  # Comprehensive cryptographic font metadata
│   └── Installer\          # Auto-generated Inno Setup scripts (.iss)
├── Data\                   # Reference datasets & baseline definitions
│   └── WindowsStockFonts.json # Official Windows 10/11 system fonts baseline
├── Docs\                   # In-depth architectural & technical documentation
│   └── Screenshots\        # High-resolution UI walkthrough screenshots
├── Fonts\                  # Master Font Library (Read-only source of truth)
│   ├── OTF Files\          # Curated OpenType fonts
│   └── TTF Files\          # Curated TrueType fonts
├── Output\                 # Final production deliverable
│   ├── Insight_Font_Suite.exe        # Standalone self-extracting installer (93.57 MB)
│   └── Insight_Font_Suite.exe.sha256 # Cryptographic verification hash
├── Reports\                # Audit logs, reconciliation matrices, and metrics
├── Tools\                  # Autonomous Python pipeline scripts
│   ├── analyzer_engine.py                # Deep OpenType/TrueType metadata parser
│   ├── advanced_forensics_and_staging.py # Deduplication & staging engine
│   ├── execute_forensic_pipeline.py      # Core forensic pipeline
│   └── generate_inno_script.py           # Hardened Inno Setup code generator
├── Build_Font_Installer.cmd# One-click Windows build launcher
├── Build_Font_Installer.ps1# Autonomous PowerShell build pipeline
└── README.md               # Repository documentation
```

---

## 🚀 How to Add New Fonts & Rebuild / طريقة إضافة خطوط وإعادة البناء

The build pipeline is completely autonomous. Adding new fonts requires **no manual coding**:

1. **Add your new font files:**
   * Place `.ttf` files into: `Fonts\TTF Files\`
   * Place `.otf` files into: `Fonts\OTF Files\`

2. **Run the One-Click Builder:**
   Double-click or run from terminal:
   ```cmd
   Build_Font_Installer.cmd
   ```

3. **Autonomous Execution:**
   The toolchain will automatically:
   * Perform cryptographic SHA-256 hashing and deduplication.
   * Parse internal TrueType/OpenType name tables and validate GDI eligibility.
   * Guard against Windows Core font collisions.
   * Update the staging payload in `Build\FontPayload\` and `Build\font-manifest.json`.
   * Generate the hardened Inno Setup script with bounded timeout registration.
   * Compile the final self-contained installer into `Output\Insight_Font_Suite.exe`.
   * Update `Output\Insight_Font_Suite.exe.sha256`.

---

## 🛡️ Non-Destructive Safety Rules / سياسات الأمان

| Scenario | Action Taken by Installer |
| :--- | :--- |
| **Font already installed in Windows** | Skipped (`onlyifdoesntexist`). Original file is untouched. |
| **System/Windows Core Font** | Excluded from payload during analysis to prevent system conflict. |
| **Exact duplicate font file** | Automatically pruned during deduplication audit. |
| **Older version of same font** | Staged version is resolved based on highest glyph count and revision. |
| **Font change broadcast** | Bounded `SendMessageTimeoutW` with 1500ms timeout (never hangs). |

---

## 🔒 Verification & Integrity / التحقق الرقمي

Every production build generates a cryptographic checksum matching the output executable:

* **Installer:** `Output\Insight_Font_Suite.exe` (93.57 MB)
* **Direct Download:** [Insight_Font_Suite.exe](https://github.com/alarifi/insight-font-suite/releases/download/v2.0.0/Insight_Font_Suite.exe)
* **Algorithm:** `SHA-256`
* **Verification Command:**
  ```powershell
  Get-FileHash -Path "Output\Insight_Font_Suite.exe" -Algorithm SHA256
  ```

---

## 📄 License & Credits / الترخيص والحقوق

* **Engineering & Architecture:** Developed for **INSIGHT Software** & Engineering Workstations.
* **Installer Engine:** Powered by Jordan Russell & Martijn Laan's [Inno Setup 7](https://jrsoftware.org/isinfo.php).
* **Metadata Parsing:** Powered by [fontTools](https://github.com/fonttools/fonttools).
* **Typography:** All font licenses belong to their respective designers, foundries, and open-source contributors (SIL Open Font License, Apache 2.0, Microsoft Core Fonts).

# Installer Technology Decision: NSIS vs. Inno Setup 6

**Document Path**: [Docs/INSTALLER_TECHNOLOGY_DECISION.md](file:///E:/PortableApps/insight%20software/%D8%AA%D8%A8%D9%8A%D8%AA%20%D8%AE%D8%B7%D9%88%D8%B7%20%D8%A7%D9%86%D8%B3%D8%A7%D9%8A%D8%AA/Docs/INSTALLER_TECHNOLOGY_DECISION.md)  
**Date**: 2026-10-03  
**Status**: DRAFT PROPOSAL (Pending User Approval)  
**Evaluated Systems**:
1. **Existing Implementation**: Nullsoft Scriptable Install System (NSIS) 3.x (Portable at `E:\PortableApps\Utilitis\PortableApps\NSISPortable\App\NSIS\makensis.exe`)
2. **Locally Installed Inno Setup**: Inno Setup version **6.0.2** (Released 2019-04-26, located at `E:\PortableApps\Inno\Inno Setup 6\ISCC.exe`)
3. **Official Vendor Inno Setup**: Inno Setup version **6.7.3** (Released 2026-05-26 by Jordan Russell / Martijn Laan on `jrsoftware.org`)

---

## 1. Executive Summary & Core Technical Problem

The objective is to produce a single, self-contained `Insight_Font_Installer.exe` that reliably restores an owner's personal font library (~3,463 validated fonts, ~500 MB payload) across diverse Windows 10/11 environments after a clean install or upgrade.

The legacy NSIS installer failed in practice because NSIS has no native font installation engine; it attempted to simulate font installation via fragile low-level Win32 API calls (`GDI32::AddFontResourceW`), incorrect registry manipulations, arbitrary 5 MB font truncation, and an OS-freezing `SendMessage WM_FONTCHANGE` loop.

Inno Setup natively incorporates font registration via its `FontInstall` directive and `{autofonts}` constant. However, as required by the project specifications, **static installer directives like `onlyifdoesntexist` are insufficient** to achieve the project's requirement of semantic version comparison (`MISSING`, `ALREADY_INSTALLED_SAME_VERSION`, `INSTALLED_VERSION_NEWER`, `BUNDLED_VERSION_NEWER`, `CONFLICT`).

This document analyzes both platforms and specifies the optimal architectural design.

---

## 2. Comprehensive Technology Matrix

| Evaluation Criterion | Legacy NSIS (3.x) | Inno Setup 6.0.2 (Local) | Inno Setup 6.7.3 (Vendor) | Winner & Assessment |
| :--- | :--- | :--- | :--- | :--- |
| **Native Font Registration** | **None.** Must manually copy to `$FONTS`, write registry keys, call GDI API, and broadcast messages. | **Native.** `FontInstall: "Name"` automatically registers font in Windows GDI and registry, and handles system notification. | **Native.** Identical robust core font engine with modern OS updates. | **Inno Setup**. Eliminates manual GDI and registry programming errors. |
| **Font Destination Abstraction** | `$WINDIR\Fonts` (Hardcoded path; does not distinguish per-user font isolation in modern Win10/11). | `{autofonts}` constant. Automatically maps to `{commonfonts}` (admin) or `{userfonts}` (non-admin). | `{autofonts}`. Supported across all Windows 10/11 builds. | **Inno Setup**. Standard-compliant font path resolution. |
| **System-Wide Font Change Notification** | Manual `SendMessage HWND_BROADCAST WM_FONTCHANGE`. (In legacy script, run inside tight loop, freezing OS). | Native setup engine broadcasts `WM_FONTCHANGE` safely upon completion. | Native setup engine broadcasts `WM_FONTCHANGE` safely upon completion. | **Inno Setup**. Prevents system GUI lockups. |
| **Solid Compression** | LZMA / Solid LZMA. | LZMA2 / Ultra64 Solid compression. | LZMA2 / Ultra64 Solid compression. | **Tie / Inno Setup**. Inno Setup LZMA2 achieves ~50% ratio on large font libraries. |
| **Unicode & Long Path Support** | Supported via `Unicode true` in NSIS 3. | Fully native Unicode Delphi runtime. | Fully native Unicode Delphi runtime with enhanced long path support. | **Inno Setup**. Robust handling of complex Arabic/Unicode font names. |
| **Progress Customization** | Low-level Win32 messages; difficult to decouple file extraction from registration. | Clean Pascal Script event hooks (`CurInstallProgressChanged`, custom TNewProgressBar). | Clean Pascal Script event hooks. | **Inno Setup**. |
| **Detailed UTF-8 Logging** | Requires third-party plugins or manual file I/O scripts. | Built-in `/LOG` parameter + simple Pascal Script `SaveStringToFile`. | Built-in `/LOG` + enhanced logging APIs. | **Inno Setup**. Clean, native logging architecture. |
| **Runtime Scripting Language** | NSIS assembly-like stack and register language (`$R0`–`$R9`, `Push`/`Pop`, `Exch`). Error-prone. | Pascal Script (Structured high-level language with functions, objects, records, and types). | Pascal Script. | **Inno Setup**. Vastly superior maintainability and safety. |

---

## 3. Official Inno Setup Font Mechanism Verification

Based on official Inno Setup documentation:

1. **`{autofonts}` Constant**:
   * Administrative install mode: maps to `{commonfonts}` (`C:\Windows\Fonts`).
   * Non-administrative mode: maps to `{userfonts}` (`%LOCALAPPDATA%\Microsoft\Windows\Fonts`).
2. **`FontInstall` Parameter**:
   * Directs Inno Setup to register the file as a font in Windows.
   * Inno Setup automatically handles registry value creation under `SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts` and appends `(TrueType)` if applicable.
   * If installing a PostScript OpenType (CFF) font, the `fontisnttruetype` flag is specified.
3. **`onlyifdoesntexist` & `uninsneveruninstall` Flags**:
   * `onlyifdoesntexist`: Prevents Inno Setup from copying over a file if it already exists in the destination.
   * `uninsneveruninstall`: Ensures user fonts are never deleted if the installer is uninstalled.

---

## 4. Architectural Analysis: Overcoming the Limitations of Static `onlyifdoesntexist`

### The Limitation
Inno Setup's `onlyifdoesntexist` is a purely binary filesystem existence check. It does **not**:
* Read font metadata (OpenType name table).
* Compare font version numbers (`Version 1.002` vs `Version 1.005`).
* Detect whether an installed font is newer or older.
* Distinguish between identical filenames with different content.

### Evaluated Architectural Options:

#### Option A: Generated `[Files]` entries with Pascal Script `Check` parameters
* Every font has a generated `[Files]` entry with a `Check: ShouldInstallFont('FontKey')` callback.
* *Pros*: Uses native Inno Setup file deployment.
* *Cons*: For 3,463 fonts, having 3,463 individual Pascal Script callback calls during file extraction introduces overhead and requires reimplementing an OpenType SFNT parser inside Pascal Script (which lacks native font table libraries).

#### Option B: Two-Phase Architecture (Pre-Scan Analyzer + Manifest-Driven Extraction)
* The installer embeds:
  1. Compressed font payload (`FontPayload.bin` or Inno Setup files).
  2. A pre-compiled font manifest (`font-manifest.json`).
  3. A lightweight, high-performance scanning helper (or native Pascal Script Win32 registry/GDI scanner).
* **Scan Phase (Page 2)**:
  * The installer queries `HKLM` and `HKCU` fonts registry to build the installed font catalog.
  * Compares bundled fonts against installed fonts by **Font Identity** (`PostScriptName` / `FullName`).
  * Classifies each font into:
    * `MISSING` -> Mark for installation.
    * `ALREADY_INSTALLED_SAME_VERSION` -> Skip.
    * `INSTALLED_VERSION_NEWER` -> Keep installed (Skip).
    * `BUNDLED_VERSION_NEWER` -> Update (Install).
    * `CONFLICT` -> Skip and log.
* **Install Phase (Page 4)**:
  * Installs only the approved subset.
  * Updates progress bar per real font.
  * Emits single `WM_FONTCHANGE` upon completion.
  * Generates UTF-8 log file.

### Recommendation: **Option B (Two-Phase Inno Setup Architecture)**
This gives the user the best of both worlds:
1. Rock-solid, native Windows font registration and `{autofonts}` management through Inno Setup.
2. Intelligent, identity-based pre-scan that prevents overwriting newer fonts and skips identical versions.

---

## 5. Local vs. Latest Inno Setup Version Compatibility

* **Local Version on PC**: Inno Setup **6.0.2** (`E:\PortableApps\Inno\Inno Setup 6\ISCC.exe`).
* **Official Vendor Latest**: Inno Setup **6.7.3** (May 2026).
* **Compatibility Assessment**:
  * Inno Setup 6.0.2 already fully supports `{autofonts}`, `FontInstall`, `uninsneveruninstall`, modern high-DPI wizard styling, solid LZMA2 compression, and complete Pascal Script engine.
  * The installer can compile immediately using the local `6.0.2` compiler without requiring external internet downloads or new software installation.
  * If the owner later upgrades to Inno Setup 6.7.x, the scripts are 100% forward-compatible.

---

## 6. Final Recommendation

**Migrate from legacy NSIS to Inno Setup 6.**

### Justification:
1. **Solves All Legacy Defects**: Eliminates GDI freezing, broken registry values, arbitrary 5 MB limits, and disk temp leakage.
2. **Standard Microsoft Font Registration**: Leverages Windows API best practices via Inno Setup's proven font engine.
3. **Professional UI & Branding**: The existing INSIGHT assets (`insight_app_256.ico`, `insight_header_full_150x57.bmp`, `insight_side_164x314.bmp`) integrate directly into Inno Setup's `WizardImageFile` and `WizardSmallImageFile` with zero distortion.
4. **Local Tooling Available**: Compiler is already installed and verified on this PC at `E:\PortableApps\Inno\Inno Setup 6\ISCC.exe`.

*(Architectural migration will proceed only upon user approval).*

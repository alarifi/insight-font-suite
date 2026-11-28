# Installer Uninstall & Font Preservation Policy

**Document Path**: [Docs/UNINSTALL_POLICY.md](file:///E:/PortableApps/insight%20software/%D8%AA%D8%A8%D9%8A%D8%AA%20%D8%AE%D8%B7%D9%88%D8%B7%20%D8%A7%D9%86%D8%B3%D8%A7%D9%8A%D8%AA/Docs/UNINSTALL_POLICY.md)  
**Date**: 2026-10-03  

---

## 1. Core Purpose of the Installer

`Insight_Font_Installer.exe` is designed as a **System Restoration and Provisioning Utility**, not a standard desktop application. Its operational objective is to restore the owner's permanent font library into Windows after fresh operating system installations, system migrations, or disk formats.

---

## 2. The Danger of Standard Uninstallation

In conventional software setups, running an uninstaller removes all files copied during setup. If applied to a font restoration tool:
* A user running "Uninstall" from Windows Settings could wipe thousands of curated fonts from `C:\Windows\Fonts`.
* Other applications (Microsoft Office, Photoshop, CAD, Corel) actively using those fonts would suffer missing glyphs, font substitutions, and broken document rendering.

---

## 3. Strict Safety Policy

To protect the owner against accidental font loss:

1. **`Uninstallable=no`**:
   * The installer is configured with `Uninstallable=no`. It does not register an uninstaller entry in Windows "Apps & Features" (Add/Remove Programs).
2. **`uninsneveruninstall` Flag on All Font Assets**:
   * Even if uninstaller functionality is ever enabled in the future, every deployed font file carries the official Inno Setup flag `uninsneveruninstall`.
3. **No Modification or Deletion of Existing System Fonts**:
   * Restored fonts become permanent assets of the operating system.
   * If the user wishes to remove an individual font face, they may do so manually through Windows Settings -> Personalization -> Fonts.

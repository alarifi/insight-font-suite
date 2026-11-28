# Legacy .FON Bitmap Font Analysis & Restoration Notes

**Document Path**: [Docs/Legacy_FON_Restoration_Notes.md](file:///E:/PortableApps/insight%20software/%D8%AA%D8%A8%D9%8A%D8%AA%20%D8%AE%D8%B7%D9%88%D8%B7%20%D8%A7%D9%86%D8%B3%D8%A7%D9%8A%D8%AA/Docs/Legacy_FON_Restoration_Notes.md)  
**Date**: 2026-10-03  
**Report Reference**: [Reports/Legacy_FON_Fonts.csv](file:///E:/PortableApps/insight%20software/%D8%AA%D8%A8%D9%8A%D8%AA%20%D8%AE%D8%B7%D9%88%D8%B7%20%D8%A7%D9%86%D8%B3%D8%A7%D9%8A%D8%AA/Reports/Legacy_FON_Fonts.csv)  

---

## 1. Inventory & Forensic Signature

The font library contains 9 `.fon` files located inside `Fonts\TTF Files\`:

| File Name | File Size (Bytes) | Header / Container Signature | Historical Origin |
| :--- | :--- | :--- | :--- |
| `HQPB6.fon` | 62,256 | 16-bit New Executable (NE) | Sakhr Arabic Windows 3.1 / Arabic MS-DOS |
| `MSHAR2.FON` | 9,616 | 16-bit New Executable (NE) | Microsoft Arabic Windows 3.11 Screen Font |
| `MSHARB.FON` | 9,616 | 16-bit New Executable (NE) | Microsoft Arabic Windows 3.11 Screen Font Bold |
| `QDSPSMB.FON` | 39,936 | 16-bit New Executable (NE) | Al-Qur'an / Sakhr Display Font |
| `QDSPSSMB.FON` | 28,672 | 16-bit New Executable (NE) | Al-Qur'an / Sakhr Display Font Simplified |
| `QEDITSMB.FON` | 10,032 | 16-bit New Executable (NE) | Al-Qur'an / Sakhr Editor Font |
| `QTRKSMB.FON` | 39,936 | 16-bit New Executable (NE) | Al-Qur'an / Sakhr Traditional Arabic Font |
| `QTRKSSMB.FON` | 28,672 | 16-bit New Executable (NE) | Al-Qur'an / Sakhr Traditional Arabic Font Simplified |
| `QURSYS.FON` | 10,304 | 16-bit New Executable (NE) | Al-Qur'an / Sakhr System Font |

---

## 2. Technical Evaluation on Modern Windows (10/11 64-bit)

1. **Architecture Incompatibility**:
   * These files are 16-bit segmented Windows New Executable (NE) dynamic-link libraries encapsulating raster glyph bitmaps (`RT_FONTDIR` and `RT_FONT` resources).
   * 64-bit Windows does not run 16-bit code natively. While GDI retains legacy compatibility functions for some `.fon` files, registering 16-bit NE raster fonts can trigger silent GDI failures or corrupt font enumeration in DirectWrite/WPF/XAML applications.
2. **Fixed-Resolution Bitmap Limitations**:
   * Unlike vector TrueType (`.ttf`) and OpenType (`.otf`) fonts, `.fon` raster fonts cannot scale smoothly to modern High-DPI, 2K, or 4K displays. Characters appear heavily pixelated and distorted outside their native pixel strike heights.
3. **Application Support**:
   * Modern office and graphics applications (Word 365, Adobe Photoshop/Illustrator, CorelDRAW, modern web browsers) do not support or render legacy bitmap fonts.

---

## 3. Preservation & Archival Recommendation

* **Policy**: **DO NOT INCLUDE** in the modern vector restoration payload.
* **Archival**: Safely copied into:
  `Archive\Legacy FON Fonts\`
* **Originals**: Retained completely untouched in the master backup folder.
* **Restoration**: If the owner specifically needs these fonts for legacy 16-bit emulation or vintage software (e.g., DOSBox, Windows 3.1 VM), they can be accessed directly from the archive.

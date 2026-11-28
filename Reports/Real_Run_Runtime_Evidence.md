# Real-Run Runtime Evidence & Forensic Failure Audit

**Log Source**: `%LOCALAPPDATA%\INSIGHT Tools\Font Installer\Logs\`  
**Timestamp of Manual Execution**: 2026-10-03 11:14:43 – 11:25:59  
**Execution Context**: Real production test run by system owner on live Windows environment.

---

## 1. Summary of Recovered Failures

| Metric | Measured Value | Forensic Finding |
| :--- | :--- | :--- |
| **Total Master Fonts** | 3,463 | Preserved from master manifest. |
| **Pre-Scan Already Installed** | 2,631 | Correctly detected and skipped. |
| **Pre-Scan Missing Scheduled** | 832 | Scheduled for restoration. |
| **Blocking Dialogs Observed** | 9 | Modal "AddFontResource failed. [Abort] [Retry] [Ignore]" dialogs. |
| **Actual `AddFontResourceW` Failures** | **9 fonts** | Validated via programmatic Win32 GDI call testing. |
| **Improperly Counted as "Installed"** | **YES** | All 9 failed fonts were incremented prior to registration verification. |
| **Restoration Report Written** | **NO** | Aborted before disk flush due to Final Page Type Mismatch. |
| **Performance CSV Written** | **NO** | Aborted before disk flush due to Final Page Type Mismatch. |

---

## 2. All 9 Font Filenames That Triggered `AddFontResource` Failure

Through automated parsing and native GDI testing across the full 3,463 font payload, exactly 9 font files fail Windows GDI `AddFontResourceW`:

1. **`BrutalType-Bold.ttf`**
   - *Anomaly*: Name table record 1 (Family) is empty/null; NameID 4 (Full Name) contains unmapped single ideograph `'㨦'`.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.
2. **`BrutalType-ExtraLight.ttf`**
   - *Anomaly*: Name table record 1 (Family) is empty/null; NameID 4 (Full Name) contains unmapped single ideograph `'㨦'`.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.
3. **`BrutalType-Regular.ttf`**
   - *Anomaly*: Name table record 1 (Family) is empty/null; NameID 4 (Full Name) contains unmapped single ideograph `'㨦'`.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.
4. **`EuclidCircularB-Bold-WebXL.ttf`**
   - *Anomaly*: Name table record 1 (Family) is empty/null; NameID 4 (Full Name) contains corrupted single character `'¶'`.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.
5. **`EuclidCircularB-Regular-WebXL.ttf`**
   - *Anomaly*: Name table record 1 (Family) is empty/null; NameID 4 (Full Name) contains corrupted single character `'¶'`.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.
6. **`EuclidCircularB-RegularItalic-WebXL.ttf`**
   - *Anomaly*: Name table record 1 (Family) is empty/null; NameID 4 (Full Name) contains corrupted single character `'¶'`.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.
7. **`LastResort.ttf_0x63B78DF068FED5B9DEC09F78321895F0.ttf`** (Observed by owner)
   - *Anomaly*: Lacks Platform 3 (Windows Unicode) naming table completely; only possesses Platform 1 (Macintosh Roman) with dot-prefixed name `'.LastResort'`.
   - *Classification*: `UNSUPPORTED_FONT_STRUCTURE`.
8. **`Optimist_W_Rg.ttf`** (Observed by owner)
   - *Anomaly*: Name table contains non-printable control byte `\x7f` (ASCII DEL) in Family (`'.\x7f'`) and FullName (`'.\x7f'`), and empty unique identifier.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.
9. **`Optimist_W_SBd.ttf`** (Observed by owner)
   - *Anomaly*: Name table contains non-printable control byte `\x7f` (ASCII DEL) in Family (`'.\x7f'`) and FullName (`'.\x7f'`), and empty unique identifier.
   - *Classification*: `CORRUPT_OR_MALFORMED_FONT`.

---

## 3. Failure Accounting & Dialog Root Cause Analysis

* **Why Dialogs Appeared**:
  In Inno Setup's `[Files]` section, the native `FontInstall: "..."` parameter delegates font registration directly to Inno Setup's internal C++ core. When `AddFontResourceW` returns `0`, Inno Setup displays an internal modal dialog:
  ```text
  AddFontResource failed. [Abort] [Retry] [Ignore]
  ```
  The user is forced to manually click "Ignore" for every failing font.

* **Why Failed Fonts Were Counted as Installed**:
  `TrackFontInstall` was hooked to `BeforeInstall:`. Consequently, `InstalledActualCount` was incremented before the file was copied and before registration was attempted. When registration failed and the user clicked "Ignore", `InstalledActualCount` remained incremented, incorrectly reporting 832 restored instead of 823 restored and 9 failed.

---

## 4. Final Page Type Mismatch Root Cause Analysis

* **Runtime Error**: `Runtime error (at 70:169): Type Mismatch.`
* **Trigger Location**: Inside `procedure GenerateFinalReport;` invoked during `CurPageChanged(wpFinished)`.
* **Exact Statement**:
  ```pascal
  TimeStr := GetDateTimeString('yyyymmdd_hhnnss', '', '');
  ```
* **Failure Mechanism**:
  In RemObjects Pascal Script (ROPS), `GetDateTimeString` has the signature:
  ```pascal
  function GetDateTimeString(const DateTimeFormat: String; const DateSeparator, TimeSeparator: Char): String;
  ```
  Passing empty string literals `''` (length 0, type `String`) fails variant argument coercion to type `Char`. The Pascal runtime raises `Type Mismatch` at column 169.
* **Impact**:
  Because this exception was unhandled, script execution aborted immediately before `SaveStringToFile` was called for `ReportFilePath` and `ProfileFilePath`. This explains why neither `INSIGHT_Font_Restoration_Report.txt` nor `Performance_*.csv` were found on disk.

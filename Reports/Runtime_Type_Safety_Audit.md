# Runtime Type Safety Audit Report

**Project Root**: `E:\PortableApps\insight software\تبيت خطوط انسايت`  
**Target ISS**: `Build\Installer\Insight_Font_Installer.iss` & `Build\Installer\Insight_Font_Installer_DEBUG.iss`  
**Toolchain**: Inno Setup 7 (7.1.0, 64-bit Architecture)  
**Date**: 2026-10-03  
**Status**: AUDITED & MINIMAL FIX VERIFIED  

---

## 1. Executive Summary

During initial testing of the compiled binary `Output\Insight_Font_Installer.exe`, launching the installer immediately produced the fatal exception:
```
Runtime error (at 36:318):
Type Mismatch.
```

Investigation through isolated reproduction script `test_type_mismatch.iss` and bytecode trace instrumentation revealed that the runtime exception occurred inside `procedure InitializeWizard` at runtime statement:
```pascal
LogFilePath := LogDir + '\InsightFontInstaller_' + GetDateTimeString('yyyymmdd_hhnnss', '', '') + '.log';
```

In Inno Setup 7 (using the RemObjects Pascal Script engine), the built-in function signature for `GetDateTimeString` is:
```pascal
function GetDateTimeString(const DateTimeFormat: String; const DateSeparator, TimeSeparator: Char): String;
```

Passing the empty string literals `''` (which have length 0) to parameters typed as `Char` causes the PascalScript runtime marshaller to fail during type coercion, resulting in runtime `Type Mismatch`.

---

## 2. Comprehensive Pascal Script Type Audit

Every statement, variable, function call, and type cast across the generated Pascal Script codebase was audited against Inno Setup 7's 64-bit RemObjects Pascal Script runtime requirements.

| Location / Routine | Variable / Expression | Expected Type | Actual Type | Risk Level | Action / Outcome |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `InitializeWizard` | `GetDateTimeString('yyyymmdd_hhnnss', '', '')` | `(String, Char, Char)` | `(String, String[0], String[0])` | **CRITICAL (FATAL)** | **Corrected to `#0, #0`**. String literal `''` cannot coerce to `Char`. `#0` is a 1-character null Char literal. |
| `LogFontOperation` | `GetDateTimeString('yyyy-mm-dd hh:nn:ss', '-', ':')` | `(String, Char, Char)` | `(String, Char, Char)` | **LOW / SAFE** | Retained. `'-'` and `':'` are single characters (length 1) and coerce validly to `Char`. |
| `[Files]` Check | `Check: ShouldInstallFont(Index)` | `Check: func(Integer)` | `Check: ShouldInstallFont(0..3462)` | **LOW / SAFE** | Verified empirically via `test_check_int.iss`. Inno Setup supports Integer Check parameters. |
| `InitializeWizard` | `SetArrayLength(ShouldInstallMap, TOTAL_FONTS)` | `(array, Integer)` | `(array of Boolean, 3463)` | **SAFE** | Valid dynamic array sizing. |
| `InitFontMetadata` | `FontMetaArray[idx].Name := '...'` | `TFontMeta.Name: String` | String literal | **SAFE** | Record definition and array indices 0..3462 fully matched. |
| `InitializeWizard` | `ExpandConstant('{localappdata}\...')` | `String` | `String` | **SAFE** | Valid constant expansion. |
| `InitializeWizard` | `ForceDirectories(LogDir)` | `String` | `String` | **SAFE** | Directory creation safe. |
| `CreateCustomWizardPages` | `CreateCustomPage(wpWelcome, ...)` | `(Integer, String, String)` | `(Integer, String, String)` | **SAFE** | `wpWelcome` is built-in integer ID 1. |
| `CreateCustomWizardPages` | `AnalysisStatusLabel.Parent := AnalysisPage.Surface` | `TWinControl` | `TWizardPage.Surface` | **SAFE** | Correct VCL hierarchy. |
| `CreateCustomWizardPages` | `AnalysisProgressLabel.Font.Style := [fsBold]` | `TFontStyles` (set) | `[fsBold]` (set) | **SAFE** | Valid Pascal set assignment. |
| `ScanInstalledWindowsFonts` | `InstalledFontsList := TStringList.Create` | `TObject` | `TStringList` | **SAFE** | Valid constructor invocation. |
| `ScanInstalledWindowsFonts` | `InstalledFontsList.Duplicates := dupIgnore` | `TDuplicates` (enum) | `dupIgnore` (enum) | **SAFE** | Valid property assignment. |
| `ScanInstalledWindowsFonts` | `RegGetValueNames(HKEY_LOCAL_MACHINE, ...)` | `(Cardinal, String, var TArrayOfString)` | `(Cardinal, String, TArrayOfString)` | **SAFE** | Registry enumeration types match. |
| `ScanInstalledWindowsFonts` | `RegQueryStringValue(HKEY_LOCAL_MACHINE, ...)` | `(Cardinal, String, String, var String)` | `(Cardinal, String, String, String)` | **SAFE** | Registry value read types match. |
| `ExecutePreScanAnalysis` | `MissingCount := MissingCount + 1` | `Integer := Integer + Integer` | `Integer` | **SAFE** | Standard integer arithmetic. |
| `ExecutePreScanAnalysis` | `InstalledFontsList.IndexOf(CleanTitle) >= 0` | `Integer >= Integer` | `Integer >= Integer` | **SAFE** | Valid string lookup and comparison. |
| `UpdateReadyPageSummary` | `IntToStr(TOTAL_FONTS)` | `Integer -> String` | `Integer -> String` | **SAFE** | Explicit type conversion function used. |
| `CurPageChanged` | `CurPageID = AnalysisPage.ID` | `Integer = Integer` | `Integer = Integer` | **SAFE** | Safe integer comparison. |
| `CurStepChanged` | `CurStep = ssPostInstall` | `TSetupStep = TSetupStep` | Enum comparison | **SAFE** | Safe enum comparison. |
| `NextButtonClick` | `Result := True` | `Boolean` | `Boolean` | **SAFE** | Safe function return. |

---

## 3. Detailed Root Cause Analysis

### Identified Failing Expression
```pascal
LogFilePath := LogDir + '\InsightFontInstaller_' + GetDateTimeString('yyyymmdd_hhnnss', '', '') + '.log';
```

* **Root Cause Function**: `GetDateTimeString`
* **Expected Types for Parameters 2 & 3**: `Char`
* **Supplied Types**: `''` (empty string of length 0)
* **Why the Inno Setup Compiler Allowed It**:  
  In Pascal syntax, string literals and character constants share the single-quote notation (`'a'`). The PascalScript pre-compiler parses string literals permissively during semantic syntax analysis and defers length/character conversion to the runtime interpreter.
* **Why the Runtime Failed**:  
  When RemObjects Pascal Script executes the compiled bytecode instruction for `GetDateTimeString`, it unmarshals the arguments from the variant stack into the native Pascal DLL signature. Because parameter 2 (`DateSeparator`) is declared as `Char` and parameter 3 (`TimeSeparator`) is declared as `Char`, the engine attempts to extract `S[1]`. For an empty string `''`, no character exists at index 1. The variant coercion routine fails and raises an unhandled `Type Mismatch` exception at runtime offset `36:318`.

### Minimal Verified Correction
Replace:
```pascal
GetDateTimeString('yyyymmdd_hhnnss', '', '')
```
With:
```pascal
GetDateTimeString('yyyymmdd_hhnnss', #0, #0)
```
Where `#0` represents the null character literal of type `Char`.

---

## 4. Verification & Validation Evidence

1. **Unit Isolation Test** (`test_type_mismatch.iss`):
   - With `''`, `''`: Throws fatal runtime exception `Type Mismatch` during `InitializeWizard`.
   - With `#0`, `#0`: Executes smoothly, returns `20261003_085159` without errors.
2. **Debug Instrumentation Build** (`Insight_Font_Installer_DEBUG.exe`):
   - Generated at: `Output\Insight_Font_Installer_DEBUG.exe`
   - File Size: `461,783,862` bytes (`440.39` MB)
   - SHA-256: `cbe47b6adfb1604c0242ef4d81d17ee141b5d70afc1147138d7a23e41db92ab6`
   - Compiled with Inno Setup 7 (`ISCC.exe`) with return code 0.
   - Startup trace logging points instrumented (`TRACE 000` through `TRACE 010`).

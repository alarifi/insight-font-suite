# INSIGHT Font Installer — Final Release Evidence Audit

**Project Root**: `E:\PortableApps\insight software\تبيت خطوط انسايت`  
**Execution Timestamp**: 2026-10-03  
**Status**: **CLEAN PRODUCTION PROJECT — FINAL DELIVERABLE VERIFIED**

---

### A. Current Active Root Tree
The active repository is clean and contains strictly the approved production components:
```text
E:\PortableApps\insight software\تبيت خطوط انسايت\
├── Fonts\                  # Master font collection (Source of truth)
│   ├── OTF Files\          # OpenType font source files
│   └── TTF Files\          # TrueType font source files
├── Build\                  # Staged payload, manifest, and generated script
│   ├── FontPayload\        # 3,463 validated staged fonts
│   ├── font-manifest.json  # Cryptographic metadata manifest
│   └── Installer\          # Insight_Font_Installer.iss
├── Data\                   # Static authoritative baseline (WindowsStockFonts.json)
├── Docs\                   # Specifications and release audit records
├── Reports\                # Inventories, collision audits, and forensic records
├── Output\                 # Deliverables only (EXE and .sha256)
├── Assets\                 # Branding assets (Current\ with icon & banners)
├── Tools\                  # Autonomous Python build & forensic scripts
├── Build_Font_Installer.cmd# One-click build launcher batch script
├── Build_Font_Installer.ps1# Master PowerShell build engine
└── README.md               # Operator and maintenance guide
```
*Note: The `Archive\` folder was intentionally removed by the owner and is not recreated.*

---

### B. Actual Font Source Counts
* **Total Physical Source Files**: 3,841 files
* **Total Bytes in `Fonts\`**: 567,527,317 bytes (541.24 MB)
* **TrueType (`.ttf`)**: 2,434 files (363.31 MB)
* **OpenType (`.otf`)**: 1,360 files (173.67 MB)
* **Legacy Bitmap (`.fon`)**: 9 files (233.44 KB)
* **Non-Font Artifacts**: 38 files (4.03 MB)

---

### C. Payload Count
* **Approved Payload Fonts**: **3,463 fonts** (staged in `Build\FontPayload\`)

---

### D. Manifest Count
* **Manifest Entries**: **3,463 fonts** (recorded in `Build\font-manifest.json`)
* Manifest count matches staged payload count exactly.

---

### E. Windows Core Count
* **Protected Windows Core Fonts**: **127 fonts** (cross-referenced against `Data\WindowsStockFonts.json` and excluded from payload).

---

### F. Existing-Font Skip Policy
* **Runtime Pre-Scan**: Pre-indexes all registered fonts in `HKLM` and `HKCU` and checks physical disk files in `{autofonts}`.
* **Safe Bypass**: Any font already present on the machine is flagged with `ShouldInstallMap[I] := False` and bypassed without touching or attempting to write.
* **Disk Integrity**: Inno Setup flag `onlyifdoesntexist` guarantees zero overwrites of existing font assets.

---

### G. No-Restart Configuration
* **Suppressed Reboots**: Enforced via `AlwaysRestart=no`, `RestartIfNeededByRun=no`, `CloseApplications=no`, and `RestartApplications=no`.
* **Zero Pending Operations**: No `restartreplace` flags exist in `[Files]`.
* **Dynamic Registration**: All restored fonts register into GDI & DirectWrite, notifying active applications via a single batched `WM_FONTCHANGE` notification at completion.
* **Callback**: Pascal `NeedRestart` unconditionally returns `False`.

---

### H. Active Inno Compiler Version
* **Compiler**: Inno Setup 7 Command-Line Compiler (`ISCC.exe`)
* **Path**: `C:\Program Files\Inno Setup 7\ISCC.exe`
* **Version**: `7.0.0.0` (Modern 64-bit compatible)

---

### I. Build Command Result
* **Command**: `cmd.exe /c "Build_Font_Installer.cmd"`
* **Exit Code**: `0` (Success)
* **Duration**: 138.3 seconds
* **Process**: Step 1 (Forensics) -> Step 2 (Staging) -> Step 3 (ISS Generation) -> Step 4 (ISCC Compilation) -> Output Verification.

---

### J. Current EXE Size
* **152.29 MB** (159,684,695 bytes)

---

### K. Current SHA-256
`31747527F0274BBE4BDA4D032C9AF59CA0FCC36A22DC541784EDDBB53B98CE95`

---

### L. Whether Stored SHA Matches
* **Computed Hash**: `31747527F0274BBE4BDA4D032C9AF59CA0FCC36A22DC541784EDDBB53B98CE95`
* **Stored Hash in `Insight_Font_Installer.exe.sha256`**: `31747527F0274BBE4BDA4D032C9AF59CA0FCC36A22DC541784EDDBB53B98CE95`
* **Result**: **MATCH**

---

### M. True Unique-Font Ingestion Test Result
* **Method**: Created a genuine, structurally valid TrueType font using `fontTools` with distinct typography identity:
  - FamilyName: `INSIGHT Workflow Test 2026`
  - FullName: `INSIGHT Workflow Test 2026 Regular`
  - PostScriptName: `INSIGHTWorkflowTest2026-Regular`
  - Version: `1.000`
* **Ingestion Verification**:
  - `Reports\Font_Inventory.csv`: Detected 3,842 files (3,841 + 1)
  - `Reports\Font_Classification_Master.csv`: Classified as `APPROVED_FOR_PAYLOAD`
  - `Build\FontPayload\`: Staged 3,464 fonts (3,463 + 1)
  - `Build\font-manifest.json`: Manifest count updated to 3,464
  - `Build\Installer\Insight_Font_Installer.iss`: Regenerated with 3,464 entries
* **Teardown**: Removed the temporary test font and re-executed pipeline; baseline count returned cleanly to 3,463.
* **Result**: **PASS**

---

### N. Whether Scratch Dependencies Exist
* **Audit**: All scripts in `Tools\` and root audited via `Reports\Active_Path_Dependency_Audit.csv`.
* **Result**: **NO.** Zero dependencies on `scratch\`, `.gemini`, or brain folders remain.

---

### O. Whether Legacy Dependencies Exist
* **Result**: **NO.** Zero NSIS scripts (`makensis`), old EXEs, or deleted `Archive\` files are referenced.

---

### P. Runtime Performance Instrumentation Status
* **Instrumentation**: Configured in Pascal Script to capture real Win32 `GetTickCount` values during pre-scan, installation, and finalization.
* **Output Path**: Automatically writes `%LOCALAPPDATA%\INSIGHT Tools\Font Installer\Logs\Performance_<timestamp>.csv` when the installer is actually executed by the operator.

---

### Q. Real Measured Runtime Speed
* **Status**: **NOT VERIFIED** (per Part 25, no full installation or auto-launch was executed; benchmarks will be captured live when the owner runs the installer manually). All unverified prior estimates have been purged.

---

### R. Confirmation on Owner Font Library Integrity
* **Confirmation**: **CONFIRMED.** No owner font source file in `Fonts\` was deleted, renamed, or modified.

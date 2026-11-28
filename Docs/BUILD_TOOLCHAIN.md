# INSIGHT Font Restoration System — Production Toolchain Specification

**Project Root**: `E:\PortableApps\insight software\تبيت خطوط انسايت`  
**Target Deliverable**: `Output\Insight_Font_Installer.exe`  
**Toolchain Status**: **VERIFIED & OPERATIONAL** (All components present locally; no internet or package installation required)

---

## 1. Primary Installer Compiler
* **Product Name**: Inno Setup 7 Command-Line Compiler
* **Executable Path**: `C:\Program Files\Inno Setup 7\ISCC.exe`
* **Version**: `7.0.0.0` (Inno Setup 7.0 Modern)
* **Architecture**: x64 / x86 native Windows Win32 PE compiler
* **Compiler Status**: Active production compiler (Launch test exit code 0)
* **Script Target**: `Build\Installer\Insight_Font_Installer.iss`
* **Output Deliverable**: `Output\Insight_Font_Installer.exe`

---

## 2. Python Forensic & Build Execution Engine
* **Interpreter**: Python 3.14.7 64-bit AMD64 (`python.exe`)
* **Standard Libraries Used**: `os`, `sys`, `json`, `csv`, `hashlib`, `shutil`, `winreg`, `struct`, `ctypes`
* **Location**: Active system environment path

---

## 3. Font Analysis & Manipulation Engine (`fontTools`)
* **Package**: `fontTools`
* **Version**: `4.66.1`
* **Installed Location**: `C:\Python314\Lib\site-packages\fontTools`
* **Capabilities Utilized**:
  - OpenType / TrueType table parsing (`ttLib.TTFont`)
  - Identity extraction (`name`, `OS/2`, `head`, `maxp`, `post`, `CFF `)
  - Glyph outline format verification (TrueType quadratic vs PostScript CFF cubic)
  - Variable font detection (`fvar`, `gvar`)
  - Pure programmatic synthetic font generation for regression testing

---

## 4. Shell & Automation Tooling
* **PowerShell**: Windows PowerShell 5.1 (`powershell.exe`)
* **Launcher**: Command script batch runner (`Build_Font_Installer.cmd`)
* **Automation Pipeline**: [`Build_Font_Installer.ps1`](file:///e:/PortableApps/insight%20software/تبيت%20خطوط%20انسايت/Build_Font_Installer.ps1)
* **Execution Mode**: Non-interactive, autonomous, fail-safe (`$ErrorActionPreference = 'Stop'`)

---

## 5. Legacy Tooling Deprecation Status
* **NSIS (Nullsoft Scriptable Install System)**: **DEPRECATED & EXCLUDED**.
  - All `.nsi` scripts have been retired per owner directive.
  - Zero NSIS dependencies remain in the active project.
* **Archive Directory**: **DEPRECATED & EXCLUDED**.
  - The entire `Archive\` directory was intentionally removed by the owner.
  - Zero build scripts depend on or recreate `Archive\`.

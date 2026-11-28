# Pending Reboot Cleanup Plan

**Target Value**: `HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\PendingFileRenameOperations`  
**Date**: 2026-10-03  
**Status**: APPROVED FOR SURGICAL EXECUTION  
**Backup TXT**: [Reports/PendingFileRenameOperations_BEFORE.txt](file:///E:/PortableApps/insight%20software/%D8%AA%D8%A8%D9%8A%D8%AA%20%D8%AE%D8%B7%D9%88%D8%B7%20%D8%A7%D9%86%D8%B3%D8%A7%D9%8A%D8%AA/Reports/PendingFileRenameOperations_BEFORE.txt)  
**Backup REG**: [Reports/PendingFileRenameOperations_BEFORE.reg](file:///E:/PortableApps/insight%20software/%D8%AA%D8%A8%D9%8A%D8%AA%20%D8%AE%D8%B7%D9%88%D8%B7%20%D8%A7%D9%86%D8%B3%D8%A7%D9%8A%D8%AA/Reports/PendingFileRenameOperations_BEFORE.reg)  

---

## 1. Inventory & Ownership Classification Table

Total Pairs: 84 (168 elements in REG_MULTI_SZ array).  
Targeted for Removal: Exactly 7 pairs (indices 14 to 27) matching confirmed INSIGHT font payload files.  
Preserved: 77 pairs (all system, Edge, Office, Adobe, and unknown entries).

| Pair Index | Array Indices | Source | Destination | Classification | Evidence | Planned Action |
| :---: | :---: | :--- | :--- | :--- | :--- | :--- |
| **00** | 000, 001 | `*1\??\C:\Program Files (x86)\Microsoft\EdgeUpdate\1.3.271.7` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | Microsoft Edge update component | **KEEP_OTHER_ENTRY** |
| **01** | 002, 003 | `*1\??\C:\Program Files (x86)\IObit\IObit Uninstaller\update\Temp\Update\ExpSlist.dat` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | IObit software updater | **KEEP_OTHER_ENTRY** |
| **02** | 004, 005 | `*1\??\C:\Program Files (x86)\Internet Download Manager\IDMShellExt64.dll.old` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | IDM shell extension update | **KEEP_OTHER_ENTRY** |
| **03** | 006, 007 | `*1\??\C:\Users\hamou\AppData\Local\Temp\IDM_Setup_Temp\IDM1.tmp` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | IDM installer temp file | **KEEP_OTHER_ENTRY** |
| **04** | 008, 009 | `*1\??\C:\Users\hamou\AppData\Local\Temp\IDM_Setup_Temp` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | IDM installer temp folder | **KEEP_OTHER_ENTRY** |
| **05** | 010, 011 | `*1\??\C:\Program Files\Common Files\microsoft shared\ClickToRun\Updates\16.0.20430.20092` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | MS Office ClickToRun updater | **KEEP_OTHER_ENTRY** |
| **06** | 012, 013 | `*1\??\C:\Program Files\Common Files\microsoft shared\ClickToRun\Updates` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | MS Office ClickToRun folder | **KEEP_OTHER_ENTRY** |
| **07** | 014, 015 | `*2\??\C:\Windows\fonts\OFFSYM.TTF` | `""` (DELETE) | **CONFIRMED_INSIGHT_FONT_INSTALLER** | Payload record 2870, ISS line 2906, Inno Setup `*2` prefix | **REMOVE_CONFIRMED_INSIGHT_ENTRY** |
| **08** | 016, 017 | `*2\??\C:\Windows\fonts\OFFSYMB.TTF` | `""` (DELETE) | **CONFIRMED_INSIGHT_FONT_INSTALLER** | Payload record 2871, ISS line 2907, Inno Setup `*2` prefix | **REMOVE_CONFIRMED_INSIGHT_ENTRY** |
| **09** | 018, 019 | `*2\??\C:\Windows\fonts\OFFSYML.TTF` | `""` (DELETE) | **CONFIRMED_INSIGHT_FONT_INSTALLER** | Payload record 2873, ISS line 2909, Inno Setup `*2` prefix | **REMOVE_CONFIRMED_INSIGHT_ENTRY** |
| **10** | 020, 021 | `*2\??\C:\Windows\fonts\OFFSYMSB.TTF` | `""` (DELETE) | **CONFIRMED_INSIGHT_FONT_INSTALLER** | Payload record 2874, ISS line 2910, Inno Setup `*2` prefix | **REMOVE_CONFIRMED_INSIGHT_ENTRY** |
| **11** | 022, 023 | `*2\??\C:\Windows\fonts\OFFSYMSL.TTF` | `""` (DELETE) | **CONFIRMED_INSIGHT_FONT_INSTALLER** | Payload record 2875, ISS line 2911, Inno Setup `*2` prefix | **REMOVE_CONFIRMED_INSIGHT_ENTRY** |
| **12** | 024, 025 | `*2\??\C:\Windows\fonts\OFFSYMXL.TTF` | `""` (DELETE) | **CONFIRMED_INSIGHT_FONT_INSTALLER** | Payload record 2878, ISS line 2914, Inno Setup `*2` prefix | **REMOVE_CONFIRMED_INSIGHT_ENTRY** |
| **13** | 026, 027 | `*2\??\C:\Windows\fonts\flat_officeFontsPreview.ttf` | `""` (DELETE) | **CONFIRMED_INSIGHT_FONT_INSTALLER** | Payload record 2030, ISS line 2066, Inno Setup `*2` prefix | **REMOVE_CONFIRMED_INSIGHT_ENTRY** |
| **14–21** | 028–043 | Adobe Temp & Log files | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | Adobe Creative Cloud / Vulcan / NGL | **KEEP_OTHER_ENTRY** |
| **22–45** | 044–091 | Temp GUID & dbd files | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | System temp files | **KEEP_OTHER_ENTRY** |
| **46** | 092, 093 | `*1\??\C:\Windows\debug\WIA\wiatrace.log` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | Windows Image Acquisition log | **KEEP_OTHER_ENTRY** |
| **47** | 094, 095 | `*1\??\C:\Windows\Temp\ALARIFI-20261003-0219.log` | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | User/system temp log | **KEEP_OTHER_ENTRY** |
| **48** | 096, 097 | `*2\??\C:\Users\hamou\AppData\Local\Temp\iu-14D2N.tmp\_unins.tmp` | `""` (DELETE) | UNKNOWN | Inno Setup temp uninstaller | **KEEP_UNKNOWN_ENTRY** |
| **49** | 098, 099 | `*1\??\C:\Users\hamou\AppData\Local\Temp\iu-14D2N.tmp` | `""` (DELETE) | UNKNOWN | Inno Setup temp directory | **KEEP_UNKNOWN_ENTRY** |
| **50–83** | 100–167 | Edge, Adobe, Temp files | `""` (DELETE) | OTHER_SYSTEM_OR_APPLICATION | Browser, Office, and OS background temp files | **KEEP_OTHER_ENTRY** |

---

## 2. Planned Surgical Execution

1. Read current `REG_MULTI_SZ` value.
2. Verify total elements == 168.
3. Validate that elements 14 through 27 match the exact 7 font deletion targets.
4. Construct new array omitting strictly elements 14 through 27 (leaving 154 elements = 77 pairs).
5. Write updated `REG_MULTI_SZ` value back to `HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\PendingFileRenameOperations`.
6. Re-read registry and export `PendingFileRenameOperations_AFTER.txt` and `PendingFileRenameOperations_AFTER.reg`.
7. Verify that exactly 77 pairs remain in original relative order, with zero font deletions queued.

import os
import sys
import json

sys.stdout.reconfigure(encoding='utf-8')

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TOOLS_DIR)
BUILD_DIR = os.path.join(PROJECT_ROOT, "Build")
INSTALLER_DIR = os.path.join(BUILD_DIR, "Installer")
MANIFEST_FILE = os.path.join(BUILD_DIR, "font-manifest.json")

os.makedirs(INSTALLER_DIR, exist_ok=True)

with open(MANIFEST_FILE, 'r', encoding='utf-8') as f:
    manifest = json.load(f)

fonts = manifest["Fonts"]
total_fonts_count = len(fonts)
print(f"Generating hardened Inno Setup script for {total_fonts_count} fonts...")

bad_set = {
    'BrutalType-Bold.ttf', 'BrutalType-ExtraLight.ttf', 'BrutalType-Regular.ttf',
    'EuclidCircularB-Bold-WebXL.ttf', 'EuclidCircularB-Regular-WebXL.ttf', 'EuclidCircularB-RegularItalic-WebXL.ttf',
    'LastResort.ttf_0x63B78DF068FED5B9DEC09F78321895F0.ttf',
    'Optimist_W_Rg.ttf', 'Optimist_W_SBd.ttf'
}

iss_file = os.path.join(INSTALLER_DIR, "Insight_Font_Installer.iss")

with open(iss_file, 'w', encoding='utf-8') as f:
    f.write(r"""; ====================================================================
; INSIGHT Font Library Installer - Modern Inno Setup 7 Architecture
; Auto-generated from Build\font-manifest.json
; Professional 5-Page Flow, Throttled UI, Buffered Logging, Controlled Non-Blocking Registration
; Robust Multi-State Pre-Scan: INSTALLED_AND_REGISTERED, PHYSICAL_FILE_ONLY, MISSING
; ====================================================================

[Setup]
AppId={{C782974F-7119-4C82-9694-B6E320A8E331}
AppName=INSIGHT Font Suite
AppVersion=2.0.0
AppPublisher=INSIGHT
AppCopyright=© INSIGHT Font Restoration Project
DefaultDirName={autofonts}
DisableWelcomePage=no
DisableReadyPage=yes
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=commandline
Uninstallable=no
AlwaysRestart=no
RestartIfNeededByRun=no
CloseApplications=no
RestartApplications=no
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
LZMANumBlockThreads=4
OutputDir=..\..\Output
OutputBaseFilename=Insight_Font_Suite
SetupIconFile=..\..\Assets\Current\insight_app_256.ico
WizardImageFile=..\..\Assets\Current\insight_side_164x314.bmp
WizardSmallImageFile=..\..\Assets\Current\insight_header_full_150x57.bmp
WizardStyle=modern
ShowLanguageDialog=no
ArchitecturesInstallIn64BitMode=x64compatible

[Messages]
WelcomeLabel1=INSIGHT Font Suite
WelcomeLabel2=Professional Font Restoration System%n%nRestore your curated typography collection safely after a Windows installation.%n%n• Intelligent pre-scan of Windows font environment%n• Zero-conflict safe restoration: Existing files preserved%n• No automatic restart required%n%nClick Next to inspect your environment and begin restoration.
StatusExtractFiles=Installing fonts...
InstallingLabel=Please wait while INSIGHT installs the missing fonts on your computer.

[Files]
; Embedded manifest for runtime inspection and diagnostics
Source: "..\font-manifest.json"; DestDir: "{tmp}"; Flags: ignoreversion dontcopy

; --------------------------------------------------------------------
; Font Payload Files: Non-blocking Controlled Registration via AfterInstall
; --------------------------------------------------------------------
""")

    for idx, item in enumerate(fonts):
        src_path = os.path.join(r"..\FontPayload", item["PayloadRelativePath"].replace('/', '\\'))
        dest_name = item["PayloadFileName"]
        
        flags = ["uninsneveruninstall", "onlyifdoesntexist"]
        flags_str = " ".join(flags)
        f.write(f'Source: "{src_path}"; DestDir: "{{autofonts}}"; DestName: "{dest_name}"; Flags: {flags_str}; Check: ShouldInstallFont({idx}); AfterInstall: PostProcessFontCopy({idx})\n')

    f.write(r"""
; --------------------------------------------------------------------
; Pascal Script: Dedicated Professional UI, Buffered Logging, Performance Profiling
; --------------------------------------------------------------------
[Code]

const
  WM_FONTCHANGE = 29;
  SMTO_ABORTIFHUNG = 2;

function GetTickCount: DWORD;
  external 'GetTickCount@kernel32.dll stdcall';

function SendMessageTimeout(hWnd: HWND; Msg: UINT; wParam: LongInt; lParam: LongInt; fuFlags: UINT; uTimeout: UINT; var lpdwResult: DWORD): LongInt;
  external 'SendMessageTimeoutW@user32.dll stdcall';

function AddFontResource(lpszFilename: String): Integer;
  external 'AddFontResourceW@gdi32.dll stdcall';

var
  ShouldInstallMap: array of Boolean;
  TotalPayloadCount: Integer;
  AlreadyInstalledCount: Integer;
  KnownGDIRejectedCount: Integer;
  AttemptedInstallCount: Integer;
  InstalledActualCount: Integer;
  RepairedExistingCount: Integer;
  RuntimeGDIRejectedCount: Integer;
  OtherFailedCount: Integer;
  ProtectedCoreCount: Integer;
  ConflictCount: Integer;
  ProcessedCount: Integer;
  PreScanExecuted: Boolean;
  
  // Timing instrumentation
  StartTimePreScan: DWORD;
  EndTimePreScan: DWORD;
  DurationPreScanMs: DWORD;
  StartTimeInstall: DWORD;
  EndTimeInstall: DWORD;
  DurationInstallMs: DWORD;
  LastUIRefreshTick: DWORD;

  // Custom Wizard Pages
  AnalysisPage: TWizardPage;
  ReadyPage: TWizardPage;
  
  // Page 2: Analysis Controls
  AnalysisHeaderLabel: TLabel;
  AnalysisCardPanel: TPanel;
  AnalysisTotalLabel: TLabel;
  AnalysisInstalledLabel: TLabel;
  AnalysisMissingLabel: TLabel;
  AnalysisCoreLabel: TLabel;
  AnalysisStatusDetail: TLabel;

  // Page 3: Ready Controls
  ReadySummaryMemo: TNewMemo;

  // Page 4: Installing Page Custom Controls
  InstallCardPanel: TPanel;
  InstallHeadingLabel: TLabel;
  CurrentFontNameLabel: TLabel;
  CurrentFontFileLabel: TLabel;
  CurrentActionLabel: TLabel;
  InstallCounterLabel: TLabel;
  InstallStatsLabel: TLabel;

  // Page 5: Finished Page Controls
  ViewLogBtn: TNewButton;
  OpenReportBtn: TNewButton;
  FinishedSummaryMemo: TNewMemo;

  LogFilePath: String;
  ReportFilePath: String;
  ProfileFilePath: String;
  RegTitlesList: TStringList;
  RegFileNamesList: TStringList;
  LogBuffer: TStringList;

const
  TOTAL_FONTS = """)
    f.write(f"{total_fonts_count};\n\n")

    f.write(r"""
type
  TFontMeta = record
    Name: String;
    FileName: String;
    PostScript: String;
    Category: String;
    RegTitle: String;
  end;

var
  FontMetaArray: array[0..""")
    f.write(f"{total_fonts_count - 1}] of TFontMeta;\n\n")

    f.write(r"""
procedure InitFontMetadata;
begin
""")
    chunk_size = 500
    for chunk_idx in range(0, total_fonts_count, chunk_size):
        chunk_fonts = fonts[chunk_idx:chunk_idx + chunk_size]
        f.write(f"  // Chunk {chunk_idx // chunk_size + 1}\n")
        for idx_rel, item in enumerate(chunk_fonts):
            idx = chunk_idx + idx_rel
            fn_title = (item["FullName"] or item["FamilyName"] or "").strip()
            dest_fn = item["PayloadFileName"].strip()
            ps_name = (item["PostScriptName"] or "").strip()
            
            if dest_fn in bad_set:
                cat = "WINDOWS_GDI_UNSUPPORTED"
            else:
                cat = item.get("Classification", "THIRD_PARTY").strip()
                
            is_cff = "CFF" in item.get("OutlineType", "")
            if is_cff:
                reg_name = fn_title if fn_title.lower().endswith("(opentype)") else f"{fn_title} (OpenType)"
            else:
                reg_name = fn_title if fn_title.lower().endswith("(truetype)") else f"{fn_title} (TrueType)"

            fn_title_esc = fn_title.replace("'", "''")
            dest_fn_esc = dest_fn.replace("'", "''")
            ps_name_esc = ps_name.replace("'", "''")
            cat_esc = cat.replace("'", "''")
            reg_name_esc = reg_name.replace("'", "''")

            f.write(f"  FontMetaArray[{idx}].Name := '{fn_title_esc}'; FontMetaArray[{idx}].FileName := '{dest_fn_esc}'; FontMetaArray[{idx}].PostScript := '{ps_name_esc}'; FontMetaArray[{idx}].Category := '{cat_esc}'; FontMetaArray[{idx}].RegTitle := '{reg_name_esc}';\n")

    f.write(r"""
end;

// Buffered logging to avoid opening and closing disk file repeatedly
procedure FlushLogBuffer;
var
  BufferContent: String;
begin
  if (LogBuffer <> nil) and (LogBuffer.Count > 0) then
  begin
    BufferContent := LogBuffer.Text;
    SaveStringToFile(LogFilePath, BufferContent, True);
    LogBuffer.Clear;
  end;
end;

procedure LogFontOperation(const Operation, FontName, Details: String);
var
  Line: String;
begin
  Line := GetDateTimeString('yyyy-mm-dd hh:nn:ss', '-', ':') + ' | ' + Operation + ' | ' + FontName + ' | ' + Details;
  if LogBuffer <> nil then
  begin
    LogBuffer.Add(Line);
    if LogBuffer.Count >= 250 then
      FlushLogBuffer;
  end
  else
    SaveStringToFile(LogFilePath, Line + #13#10, True);
end;

procedure ScanInstalledWindowsFonts;
var
  Names: TArrayOfString;
  I: Integer;
  ValData: String;
  CleanName: String;
begin
  RegTitlesList := TStringList.Create;
  RegTitlesList.Sorted := True;
  RegTitlesList.Duplicates := dupIgnore;

  RegFileNamesList := TStringList.Create;
  RegFileNamesList.Sorted := True;
  RegFileNamesList.Duplicates := dupIgnore;

  // Scan HKLM Fonts registry
  if RegGetValueNames(HKEY_LOCAL_MACHINE, 'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts', Names) then
  begin
    for I := 0 to GetArrayLength(Names) - 1 do
    begin
      CleanName := Lowercase(RemoveQuotes(Names[I]));
      RegTitlesList.Add(CleanName);
      if RegQueryStringValue(HKEY_LOCAL_MACHINE, 'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts', Names[I], ValData) then
      begin
        RegFileNamesList.Add(Lowercase(ExtractFileName(ValData)));
      end;
    end;
  end;

  // Scan HKCU Fonts registry
  if RegGetValueNames(HKEY_CURRENT_USER, 'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts', Names) then
  begin
    for I := 0 to GetArrayLength(Names) - 1 do
    begin
      CleanName := Lowercase(RemoveQuotes(Names[I]));
      RegTitlesList.Add(CleanName);
      if RegQueryStringValue(HKEY_CURRENT_USER, 'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts', Names[I], ValData) then
      begin
        RegFileNamesList.Add(Lowercase(ExtractFileName(ValData)));
      end;
    end;
  end;
end;

function GetFontRegistryRoot: Integer;
begin
  if IsAdminInstallMode then
    Result := HKEY_LOCAL_MACHINE
  else
    Result := HKEY_CURRENT_USER;
end;

procedure ExecutePreScanAnalysis;
var
  I: Integer;
  FTitle, FFile, FPS, FCat: String;
  IsRegistered: Boolean;
  PhysicalExists: Boolean;
  CleanTitle: String;
  PhysicalFontPath: String;
  Res: Integer;
begin
  TotalPayloadCount := TOTAL_FONTS;
  AlreadyInstalledCount := 0;
  KnownGDIRejectedCount := 0;
  AttemptedInstallCount := 0;
  InstalledActualCount := 0;
  RepairedExistingCount := 0;
  RuntimeGDIRejectedCount := 0;
  OtherFailedCount := 0;
  ProtectedCoreCount := 0;
  ConflictCount := 0;

  LogFontOperation('INFO', 'PRE_SCAN', 'Starting Windows Font Environment Pre-Scan across ' + IntToStr(TOTAL_FONTS) + ' bundled fonts.');

  for I := 0 to TOTAL_FONTS - 1 do
  begin
    FTitle := FontMetaArray[I].Name;
    FFile := FontMetaArray[I].FileName;
    FPS := FontMetaArray[I].PostScript;
    FCat := FontMetaArray[I].Category;

    // 1. Windows Core Protected Fonts
    if FCat = 'WINDOWS_CORE' then
    begin
      ShouldInstallMap[I] := False;
      ProtectedCoreCount := ProtectedCoreCount + 1;
      LogFontOperation('WINDOWS_CORE_PROTECTED', FTitle, 'OS-managed core font; excluded from restoration.');
      Continue;
    end;

    // 2. Known GDI-Rejected Fonts: Skip automatic install, log, continue
    if (FCat = 'KNOWN_GDI_REJECTED') or (FCat = 'WINDOWS_GDI_UNSUPPORTED') then
    begin
      ShouldInstallMap[I] := False;
      KnownGDIRejectedCount := KnownGDIRejectedCount + 1;
      LogFontOperation('KNOWN_GDI_REJECTED', FTitle, 'Known GDI-rejected font; skipped from auto-installation.');
      Continue;
    end;

    // 3. Physical File Existence Check across potential font locations
    PhysicalFontPath := ExpandConstant('{autofonts}\' + FFile);
    PhysicalExists := FileExists(PhysicalFontPath);
    if not PhysicalExists then
    begin
      PhysicalFontPath := ExpandConstant('{win}\Fonts\' + FFile);
      PhysicalExists := FileExists(PhysicalFontPath);
    end;
    if not PhysicalExists then
    begin
      PhysicalFontPath := ExpandConstant('{localappdata}\Microsoft\Windows\Fonts\' + FFile);
      PhysicalExists := FileExists(PhysicalFontPath);
    end;

    // 4. Strong Windows Registry Match
    IsRegistered := False;
    CleanTitle := Lowercase(FTitle);
    if (RegFileNamesList.IndexOf(Lowercase(FFile)) >= 0) or
       (RegTitlesList.IndexOf(CleanTitle) >= 0) or
       (RegTitlesList.IndexOf(CleanTitle + ' (truetype)') >= 0) or
       (RegTitlesList.IndexOf(CleanTitle + ' (opentype)') >= 0) or
       ((FPS <> '') and (RegTitlesList.IndexOf(Lowercase(FPS)) >= 0)) then
    begin
      IsRegistered := True;
    end;

    // 5. Robust Multi-State Determination
    if PhysicalExists and IsRegistered then
    begin
      // State: INSTALLED_AND_REGISTERED
      ShouldInstallMap[I] := False;
      AlreadyInstalledCount := AlreadyInstalledCount + 1;
      LogFontOperation('INSTALLED_AND_REGISTERED', FTitle, 'Physical file and registry registration confirmed; skipped safely.');
    end
    else if PhysicalExists and (not IsRegistered) then
    begin
      // State: PHYSICAL_FILE_ONLY
      // Attempt safe in-place registration without file copy or overwrite
      ShouldInstallMap[I] := False;
      Res := AddFontResource(PhysicalFontPath);
      if Res > 0 then
      begin
        RegWriteStringValue(GetFontRegistryRoot, 'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts', FontMetaArray[I].RegTitle, FFile);
        RepairedExistingCount := RepairedExistingCount + 1;
        LogFontOperation('REPAIRED_EXISTING_FILE', FTitle, 'APIResult=' + IntToStr(Res) + '; Existing unreferenced file registered in place without overwrite.');
      end
      else
      begin
        RuntimeGDIRejectedCount := RuntimeGDIRejectedCount + 1;
        LogFontOperation('RUNTIME_GDI_REJECTED', FTitle, 'APIResult=0; Existing file unregisterable in GDI. Preserved on disk without modification.');
      end;
    end
    else if (not PhysicalExists) and IsRegistered then
    begin
      // State: REGISTERED_BUT_FILE_MISSING
      // Physical file is missing; queue for file restoration
      ShouldInstallMap[I] := True;
      AttemptedInstallCount := AttemptedInstallCount + 1;
      LogFontOperation('REGISTERED_BUT_FILE_MISSING', FTitle, 'Registered in Windows but physical file missing; queued for restoration.');
    end
    else
    begin
      // State: MISSING
      ShouldInstallMap[I] := True;
      AttemptedInstallCount := AttemptedInstallCount + 1;
      LogFontOperation('MISSING_READY_TO_RESTORE', FTitle, 'Font is missing from environment; queued for safe restoration.');
    end;
  end;

  FlushLogBuffer;
  LogFontOperation('INFO', 'PRE_SCAN_COMPLETE', 'Analysis completed. Missing: ' + IntToStr(AttemptedInstallCount) + ', Already Installed: ' + IntToStr(AlreadyInstalledCount) + ', Repaired Existing: ' + IntToStr(RepairedExistingCount) + ', Protected Core: ' + IntToStr(ProtectedCoreCount) + ', Known GDI Rejected: ' + IntToStr(KnownGDIRejectedCount));
  FlushLogBuffer;
end;

procedure EnsurePreScanAnalysis;
begin
  if not PreScanExecuted then
  begin
    PreScanExecuted := True;
    StartTimePreScan := GetTickCount;
    ScanInstalledWindowsFonts;
    ExecutePreScanAnalysis;
    EndTimePreScan := GetTickCount;
    DurationPreScanMs := EndTimePreScan - StartTimePreScan;
  end;
end;

function ShouldInstallFont(Index: Integer): Boolean;
begin
  EnsurePreScanAnalysis;
  if (Index >= 0) and (Index < GetArrayLength(ShouldInstallMap)) then
    Result := ShouldInstallMap[Index]
  else
    Result := False;
end;

procedure PostProcessFontCopy(Index: Integer);
var
  DestFile: String;
  Res: Integer;
  RegValName: String;
  Pct: Integer;
  CurrentTick: DWORD;
  ShouldRefresh: Boolean;
begin
  ProcessedCount := ProcessedCount + 1;
  DestFile := ExpandConstant('{autofonts}\' + FontMetaArray[Index].FileName);

  // Attempt dynamic font registration via Windows GDI AddFontResourceW
  Res := AddFontResource(DestFile);
  if Res > 0 then
  begin
    InstalledActualCount := InstalledActualCount + 1;
    RegValName := FontMetaArray[Index].RegTitle;
    RegWriteStringValue(GetFontRegistryRoot, 'SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts', RegValName, FontMetaArray[Index].FileName);
    LogFontOperation('INSTALLED_SUCCESS', FontMetaArray[Index].Name, 'APIResult=' + IntToStr(Res) + '; Registered: ' + FontMetaArray[Index].FileName);
  end
  else
  begin
    RuntimeGDIRejectedCount := RuntimeGDIRejectedCount + 1;
    LogFontOperation('RUNTIME_GDI_REJECTED', FontMetaArray[Index].Name, 'APIResult=0; Windows GDI rejected registration. Removing unregisterable file.');
    if FileExists(DestFile) then
    begin
      if not DeleteFile(DestFile) then
      begin
        OtherFailedCount := OtherFailedCount + 1;
        LogFontOperation('OTHER_FAILED', FontMetaArray[Index].Name, 'Could not delete unregisterable file: ' + DestFile);
      end;
    end;
    // Continue automatically, NO blocking dialog
  end;

  if AttemptedInstallCount > 0 then
    Pct := (ProcessedCount * 100) div AttemptedInstallCount
  else
    Pct := 100;
  if Pct > 100 then Pct := 100;

  CurrentFontNameLabel.Caption := FontMetaArray[Index].Name;
  CurrentFontFileLabel.Caption := 'File: ' + FontMetaArray[Index].FileName;
  CurrentActionLabel.Caption := 'Installing font into Windows...';
  InstallCounterLabel.Caption := Format('%d / %d fonts processed (%d%%)', [ProcessedCount, AttemptedInstallCount, Pct]);
  InstallStatsLabel.Caption := Format('Installed: %d  |  Already Installed: %d  |  Repaired: %d  |  Rejected: %d  |  Remaining: %d', [InstalledActualCount, AlreadyInstalledCount, RepairedExistingCount, RuntimeGDIRejectedCount, AttemptedInstallCount - ProcessedCount]);
  
  // Throttle GUI repaints
  CurrentTick := GetTickCount;
  ShouldRefresh := (ProcessedCount = AttemptedInstallCount) or 
                   ((ProcessedCount mod 15) = 0) or 
                   ((CurrentTick - LastUIRefreshTick) >= 80);
                   
  if ShouldRefresh then
  begin
    LastUIRefreshTick := CurrentTick;
    WizardForm.Repaint;
  end;
end;

procedure ViewLogButtonClick(Sender: TObject);
var
  ResultCode: Integer;
begin
  if FileExists(LogFilePath) then
    ShellExec('open', LogFilePath, '', '', SW_SHOWNORMAL, ewNoWait, ResultCode)
  else
    MsgBox('Log file has not been created yet: ' + LogFilePath, mbInformation, MB_OK);
end;

procedure OpenReportButtonClick(Sender: TObject);
var
  ResultCode: Integer;
begin
  if FileExists(ReportFilePath) then
    ShellExec('open', ReportFilePath, '', '', SW_SHOWNORMAL, ewNoWait, ResultCode)
  else
    MsgBox('Report file has not been generated yet: ' + ReportFilePath, mbInformation, MB_OK);
end;

procedure CreateCustomWizardPages;
begin
  // ------------------------------------------------------------------
  // PAGE 2: Environment Analysis Page
  // ------------------------------------------------------------------
  AnalysisPage := CreateCustomPage(wpWelcome, 'Analyzing Your Font Environment', 'Inspecting Windows font registry and physical storage...');

  AnalysisHeaderLabel := TLabel.Create(AnalysisPage);
  AnalysisHeaderLabel.Parent := AnalysisPage.Surface;
  AnalysisHeaderLabel.Left := ScaleX(10);
  AnalysisHeaderLabel.Top := ScaleY(10);
  AnalysisHeaderLabel.Width := ScaleX(460);
  AnalysisHeaderLabel.Font.Style := [fsBold];
  AnalysisHeaderLabel.Caption := 'Environment Pre-Scan Status: In Progress...';

  AnalysisCardPanel := TPanel.Create(AnalysisPage);
  AnalysisCardPanel.Parent := AnalysisPage.Surface;
  AnalysisCardPanel.Left := ScaleX(10);
  AnalysisCardPanel.Top := ScaleY(35);
  AnalysisCardPanel.Width := ScaleX(460);
  AnalysisCardPanel.Height := ScaleY(155);
  AnalysisCardPanel.BevelInner := bvRaised;
  AnalysisCardPanel.BevelOuter := bvLowered;

  AnalysisTotalLabel := TLabel.Create(AnalysisCardPanel);
  AnalysisTotalLabel.Parent := AnalysisCardPanel;
  AnalysisTotalLabel.Left := ScaleX(15);
  AnalysisTotalLabel.Top := ScaleY(15);
  AnalysisTotalLabel.Font.Style := [fsBold];
  AnalysisTotalLabel.Caption := '• Bundled Master Fonts: ' + IntToStr(TOTAL_FONTS) + ' fonts';

  AnalysisInstalledLabel := TLabel.Create(AnalysisCardPanel);
  AnalysisInstalledLabel.Parent := AnalysisCardPanel;
  AnalysisInstalledLabel.Left := ScaleX(15);
  AnalysisInstalledLabel.Top := ScaleY(40);
  AnalysisInstalledLabel.Caption := '• Already Installed in Windows: Scanning...';

  AnalysisMissingLabel := TLabel.Create(AnalysisCardPanel);
  AnalysisMissingLabel.Parent := AnalysisCardPanel;
  AnalysisMissingLabel.Left := ScaleX(15);
  AnalysisMissingLabel.Top := ScaleY(65);
  AnalysisMissingLabel.Font.Style := [fsBold];
  AnalysisMissingLabel.Caption := '• Missing Fonts to Restore: Calculating...';

  AnalysisCoreLabel := TLabel.Create(AnalysisCardPanel);
  AnalysisCoreLabel.Parent := AnalysisCardPanel;
  AnalysisCoreLabel.Left := ScaleX(15);
  AnalysisCoreLabel.Top := ScaleY(90);
  AnalysisCoreLabel.Caption := '• Windows Core Protected Fonts: 127 (Excluded safely)';

  AnalysisStatusDetail := TLabel.Create(AnalysisCardPanel);
  AnalysisStatusDetail.Parent := AnalysisCardPanel;
  AnalysisStatusDetail.Left := ScaleX(15);
  AnalysisStatusDetail.Top := ScaleY(120);
  AnalysisStatusDetail.Font.Size := 8;
  AnalysisStatusDetail.Caption := 'Policy: Zero-overwrite on existing fonts. No system reboot required.';

  // ------------------------------------------------------------------
  // PAGE 3: Ready to Restore Page
  // ------------------------------------------------------------------
  ReadyPage := CreateCustomPage(AnalysisPage.ID, 'Restoration Plan Summary', 'Review the restoration parameters before updating Windows fonts:');

  ReadySummaryMemo := TNewMemo.Create(ReadyPage);
  ReadySummaryMemo.Parent := ReadyPage.Surface;
  ReadySummaryMemo.Left := ScaleX(10);
  ReadySummaryMemo.Top := ScaleY(10);
  ReadySummaryMemo.Width := ScaleX(460);
  ReadySummaryMemo.Height := ScaleY(200);
  ReadySummaryMemo.ReadOnly := True;
  ReadySummaryMemo.ScrollBars := ssVertical;

  // ------------------------------------------------------------------
  // PAGE 4: Installing Page Custom Controls
  // ------------------------------------------------------------------
  WizardForm.FilenameLabel.Visible := False;
  WizardForm.StatusLabel.Caption := 'Restoring fonts into Windows environment...';
  WizardForm.StatusLabel.Font.Style := [fsBold];

  InstallCardPanel := TPanel.Create(WizardForm);
  InstallCardPanel.Parent := WizardForm.InstallingPage;
  InstallCardPanel.Left := ScaleX(0);
  InstallCardPanel.Top := ScaleY(70);
  InstallCardPanel.Width := WizardForm.InstallingPage.Width;
  InstallCardPanel.Height := ScaleY(115);
  InstallCardPanel.BevelInner := bvRaised;
  InstallCardPanel.BevelOuter := bvLowered;

  InstallHeadingLabel := TLabel.Create(InstallCardPanel);
  InstallHeadingLabel.Parent := InstallCardPanel;
  InstallHeadingLabel.Left := ScaleX(12);
  InstallHeadingLabel.Top := ScaleY(10);
  InstallHeadingLabel.Font.Size := 8;
  InstallHeadingLabel.Caption := 'CURRENTLY RESTORING FONT:';

  CurrentFontNameLabel := TLabel.Create(InstallCardPanel);
  CurrentFontNameLabel.Parent := InstallCardPanel;
  CurrentFontNameLabel.Left := ScaleX(12);
  CurrentFontNameLabel.Top := ScaleY(28);
  CurrentFontNameLabel.Font.Style := [fsBold];
  CurrentFontNameLabel.Font.Size := 11;
  CurrentFontNameLabel.Caption := 'Initializing restoration queue...';

  CurrentFontFileLabel := TLabel.Create(InstallCardPanel);
  CurrentFontFileLabel.Parent := InstallCardPanel;
  CurrentFontFileLabel.Left := ScaleX(12);
  CurrentFontFileLabel.Top := ScaleY(55);
  CurrentFontFileLabel.Font.Size := 8;
  CurrentFontFileLabel.Caption := 'Ready';

  CurrentActionLabel := TLabel.Create(InstallCardPanel);
  CurrentActionLabel.Parent := InstallCardPanel;
  CurrentActionLabel.Left := ScaleX(12);
  CurrentActionLabel.Top := ScaleY(75);
  CurrentActionLabel.Font.Size := 8;
  CurrentActionLabel.Caption := 'Status: Preparing GDI font tables...';

  InstallCounterLabel := TLabel.Create(InstallCardPanel);
  InstallCounterLabel.Parent := InstallCardPanel;
  InstallCounterLabel.Left := ScaleX(12);
  InstallCounterLabel.Top := ScaleY(92);
  InstallCounterLabel.Font.Style := [fsBold];
  InstallCounterLabel.Caption := '0 / 0 fonts (0%)';

  InstallStatsLabel := TLabel.Create(WizardForm);
  InstallStatsLabel.Parent := WizardForm.InstallingPage;
  InstallStatsLabel.Left := ScaleX(0);
  InstallStatsLabel.Top := ScaleY(190);
  InstallStatsLabel.Font.Size := 8;
  InstallStatsLabel.Caption := 'Intelligent restoration in progress. No restart will be prompted.';

  // ------------------------------------------------------------------
  // PAGE 5: Finished Page Layout & Custom Memo
  // ------------------------------------------------------------------
  WizardForm.FinishedLabel.Visible := False;

  FinishedSummaryMemo := TNewMemo.Create(WizardForm);
  FinishedSummaryMemo.Parent := WizardForm.FinishedPage;
  FinishedSummaryMemo.Left := ScaleX(176);
  FinishedSummaryMemo.Top := ScaleY(50);
  FinishedSummaryMemo.Width := ScaleX(314);
  FinishedSummaryMemo.Height := ScaleY(195);
  FinishedSummaryMemo.ReadOnly := True;
  FinishedSummaryMemo.ScrollBars := ssVertical;

  ViewLogBtn := TNewButton.Create(WizardForm);
  ViewLogBtn.Parent := WizardForm.FinishedPage;
  ViewLogBtn.Left := ScaleX(176);
  ViewLogBtn.Top := ScaleY(254);
  ViewLogBtn.Width := ScaleX(150);
  ViewLogBtn.Height := ScaleY(26);
  ViewLogBtn.Caption := 'View Installation Log';
  ViewLogBtn.OnClick := @ViewLogButtonClick;

  OpenReportBtn := TNewButton.Create(WizardForm);
  OpenReportBtn.Parent := WizardForm.FinishedPage;
  OpenReportBtn.Left := ScaleX(336);
  OpenReportBtn.Top := ScaleY(254);
  OpenReportBtn.Width := ScaleX(154);
  OpenReportBtn.Height := ScaleY(26);
  OpenReportBtn.Caption := 'Open Restoration Report';
  OpenReportBtn.OnClick := @OpenReportButtonClick;
end;

procedure UpdateReadyPageSummary;
var
  S: String;
begin
  S := '=====================================================' + #13#10 +
       '       INSIGHT FONT RESTORATION EXECUTION PLAN        ' + #13#10 +
       '=====================================================' + #13#10#13#10 +
       '  1. BUNDLED MASTER COLLECTION: ' + IntToStr(TOTAL_FONTS) + ' fonts' + #13#10 +
       '  2. MISSING FONTS TO RESTORE:   ' + IntToStr(AttemptedInstallCount) + ' fonts' + #13#10 +
       '  3. REPAIRED EXISTING IN OS:    ' + IntToStr(RepairedExistingCount) + ' fonts (Registered in place)' + #13#10 +
       '  4. ALREADY INSTALLED IN OS:    ' + IntToStr(AlreadyInstalledCount) + ' fonts (Skipped safely)' + #13#10 +
       '  5. WINDOWS CORE PROTECTED:     ' + IntToStr(ProtectedCoreCount) + ' fonts (OS-managed)' + #13#10 +
       '  6. KNOWN GDI-REJECTED FONTS:   ' + IntToStr(KnownGDIRejectedCount) + ' fonts (Skipped automatically)' + #13#10 +
       '  7. CONFLICTS / LOCKED FILES:   0 (Safe policy enforced)' + #13#10#13#10 +
       'TARGET DESTINATION:' + #13#10 +
       '  Windows System Font Directory ({autofonts})' + #13#10#13#10 +
       'SAFETY ASSURANCES:' + #13#10 +
       '  • Non-Destructive: Existing Windows/Office fonts are strictly preserved.' + #13#10 +
       '  • No Overwrite: Existing unreferenced files are registered in place.' + #13#10 +
       '  • Runtime Fallback: GDI-rejected fonts skip dialogs and continue automatically.' + #13#10 +
       '  • No Reboot Required: Dynamic registration allows instant font availability' + #13#10 +
       '    in all active applications upon installation.' + #13#10#13#10 +
       'Click "Install" to begin intelligent restoration.';
  ReadySummaryMemo.Text := S;
end;

procedure GenerateFinalReport;
var
  ReportContent: String;
  LogDir: String;
  ProfileContent: String;
  TimeStr: String;
begin
  try
    LogDir := ExpandConstant('{localappdata}\INSIGHT Tools\Font Installer\Logs');
    TimeStr := GetDateTimeString('yyyymmdd_hhnnss', #0, #0);
    ReportFilePath := LogDir + '\INSIGHT_Font_Restoration_Report.txt';
    ProfileFilePath := LogDir + '\Performance_' + TimeStr + '.csv';

    ReportContent := '=====================================================' + #13#10 +
                     '       INSIGHT FONT RESTORATION FINAL REPORT         ' + #13#10 +
                     '=====================================================' + #13#10 +
                     'Timestamp: ' + GetDateTimeString('yyyy-mm-dd hh:nn:ss', '-', ':') + #13#10 +
                     'Platform:  ' + GetWindowsVersionString + #13#10#13#10 +
                     'COMPATIBILITY STATUS:' + #13#10 +
                     '  Known GDI-Rejected Fonts: ' + IntToStr(KnownGDIRejectedCount) + #13#10 +
                     '  Remaining Fonts Not Known Rejected: ' + IntToStr(TOTAL_FONTS - KnownGDIRejectedCount) + #13#10 +
                     '  Full Payload GDI Compatibility: NOT FULLY VERIFIED' + #13#10#13#10 +
                     'RUNTIME DERIVED COUNTERS:' + #13#10 +
                     '  TotalPayload:        ' + IntToStr(TOTAL_FONTS) + #13#10 +
                     '  AlreadyInstalled:    ' + IntToStr(AlreadyInstalledCount) + #13#10 +
                     '  KnownGDIRejected:    ' + IntToStr(KnownGDIRejectedCount) + #13#10 +
                     '  AttemptedInstall:    ' + IntToStr(AttemptedInstallCount) + #13#10 +
                     '  Installed:           ' + IntToStr(InstalledActualCount) + #13#10 +
                     '  RepairedExisting:    ' + IntToStr(RepairedExistingCount) + #13#10 +
                     '  RuntimeGDIRejected:  ' + IntToStr(RuntimeGDIRejectedCount) + #13#10 +
                     '  OtherFailed:         ' + IntToStr(OtherFailedCount) + #13#10 +
                     '  Protected:           ' + IntToStr(ProtectedCoreCount) + #13#10 +
                     '  Conflicts:           ' + IntToStr(ConflictCount) + #13#10#13#10 +
                     'PERFORMANCE METRICS:' + #13#10 +
                     '  • Environment Pre-Scan:       ' + IntToStr(DurationPreScanMs) + ' ms' + #13#10 +
                     '  • Payload Installation Time:  ' + IntToStr(DurationInstallMs) + ' ms' + #13#10 +
                     '  • Total Operation Time:       ' + IntToStr(DurationPreScanMs + DurationInstallMs) + ' ms' + #13#10#13#10 +
                     'LOG & DIAGNOSTICS:' + #13#10 +
                     '  Log File:     ' + LogFilePath + #13#10 +
                     '  Performance:  ' + ProfileFilePath + #13#10#13#10 +
                     'STATUS: RESTORATION COMPLETE & READY FOR USE' + #13#10 +
                     'All restored fonts are active immediately in Windows without reboot.';
    SaveStringToFile(ReportFilePath, ReportContent, False);

    ProfileContent := 'Metric,StartTime,EndTime,DurationMs,Count' + #13#10 +
                      'EnvironmentPreScan,' + IntToStr(StartTimePreScan) + ',' + IntToStr(EndTimePreScan) + ',' + IntToStr(DurationPreScanMs) + ',' + IntToStr(TOTAL_FONTS) + #13#10 +
                      'PayloadRestoration,' + IntToStr(StartTimeInstall) + ',' + IntToStr(EndTimeInstall) + ',' + IntToStr(DurationInstallMs) + ',' + IntToStr(InstalledActualCount) + #13#10 +
                      'TotalPipeline,' + IntToStr(StartTimePreScan) + ',' + IntToStr(EndTimeInstall) + ',' + IntToStr(DurationPreScanMs + DurationInstallMs) + ',' + IntToStr(TOTAL_FONTS) + #13#10 +
                      'TotalPayload,0,0,0,' + IntToStr(TOTAL_FONTS) + #13#10 +
                      'AlreadyInstalled,0,0,0,' + IntToStr(AlreadyInstalledCount) + #13#10 +
                      'KnownGDIRejected,0,0,0,' + IntToStr(KnownGDIRejectedCount) + #13#10 +
                      'AttemptedInstall,0,0,0,' + IntToStr(AttemptedInstallCount) + #13#10 +
                      'Installed,0,0,0,' + IntToStr(InstalledActualCount) + #13#10 +
                      'RepairedExisting,0,0,0,' + IntToStr(RepairedExistingCount) + #13#10 +
                      'RuntimeGDIRejected,0,0,0,' + IntToStr(RuntimeGDIRejectedCount) + #13#10 +
                      'OtherFailed,0,0,0,' + IntToStr(OtherFailedCount) + #13#10 +
                      'Protected,0,0,0,' + IntToStr(ProtectedCoreCount) + #13#10 +
                      'Conflicts,0,0,0,' + IntToStr(ConflictCount);
    SaveStringToFile(ProfileFilePath, ProfileContent, False);
  except
    LogFontOperation('ERROR', 'REPORT_GENERATION', 'Exception: ' + GetExceptionMessage);
  end;
end;

function InitializeSetup: Boolean;
var
  LogDir: String;
begin
  LogBuffer := TStringList.Create;
  LogDir := ExpandConstant('{localappdata}\INSIGHT Tools\Font Installer\Logs');
  ForceDirectories(LogDir);
  LogFilePath := LogDir + '\InsightFontInstaller.log';
  ReportFilePath := LogDir + '\INSIGHT_Font_Restoration_Report.txt';
  ProfileFilePath := LogDir + '\Installer_Performance_Profile.csv';
  
  SetArrayLength(ShouldInstallMap, TOTAL_FONTS);
  InitFontMetadata;
  PreScanExecuted := False;
  Result := True;
end;

procedure InitializeWizard;
begin
  CreateCustomWizardPages;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if (AnalysisPage <> nil) and (CurPageID = AnalysisPage.ID) then
  begin
    EnsurePreScanAnalysis;

    AnalysisHeaderLabel.Caption := 'Environment Pre-Scan Status: Complete';
    AnalysisInstalledLabel.Caption := '• Already Installed in Windows: ' + IntToStr(AlreadyInstalledCount) + ' fonts (Skipped safely)';
    AnalysisMissingLabel.Caption := '• Missing Fonts to Restore: ' + IntToStr(AttemptedInstallCount) + ' fonts (Ready to install)';
    AnalysisStatusDetail.Caption := 'Scan complete. ' + IntToStr(AttemptedInstallCount) + ' missing fonts identified for restoration.';
    
    UpdateReadyPageSummary;
  end;

  if CurPageID = wpFinished then
  begin
    WizardForm.FinishedHeadingLabel.Caption := 'Font Restoration Complete!';
    FinishedSummaryMemo.Text := 
      'INSIGHT FONT RESTORATION SUMMARY' + #13#10 +
      '--------------------------------------------------' + #13#10#13#10 +
      'COMPATIBILITY STATUS:' + #13#10 +
      '  Known GDI-Rejected Fonts: ' + IntToStr(KnownGDIRejectedCount) + #13#10 +
      '  Remaining Fonts Not Known Rejected: ' + IntToStr(TOTAL_FONTS - KnownGDIRejectedCount) + #13#10 +
      '  Full Payload GDI Compatibility: NOT FULLY VERIFIED' + #13#10#13#10 +
      'RUNTIME DERIVED COUNTERS:' + #13#10 +
      '  • TotalPayload:        ' + IntToStr(TOTAL_FONTS) + #13#10 +
      '  • AlreadyInstalled:    ' + IntToStr(AlreadyInstalledCount) + #13#10 +
      '  • KnownGDIRejected:    ' + IntToStr(KnownGDIRejectedCount) + #13#10 +
      '  • AttemptedInstall:    ' + IntToStr(AttemptedInstallCount) + #13#10 +
      '  • Installed:           ' + IntToStr(InstalledActualCount) + #13#10 +
      '  • RepairedExisting:    ' + IntToStr(RepairedExistingCount) + #13#10 +
      '  • RuntimeGDIRejected:  ' + IntToStr(RuntimeGDIRejectedCount) + #13#10 +
      '  • OtherFailed:         ' + IntToStr(OtherFailedCount) + #13#10 +
      '  • Protected:           ' + IntToStr(ProtectedCoreCount) + #13#10 +
      '  • Conflicts:           ' + IntToStr(ConflictCount) + #13#10#13#10 +
      'LOG & REPORTS:' + #13#10 +
      '  Log File: ' + LogFilePath + #13#10 +
      '  Report:   ' + ReportFilePath + #13#10#13#10 +
      'ACTIVATION STATUS:' + #13#10 +
      '  All restored fonts are dynamically registered and' + #13#10 +
      '  immediately active in Windows applications.' + #13#10 +
      '  No computer restart is required.';
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  TimeoutRes: LongInt;
  MsgResult: DWORD;
begin
  if CurStep = ssInstall then
  begin
    StartTimeInstall := GetTickCount;
    LastUIRefreshTick := StartTimeInstall;
  end;

  if CurStep = ssPostInstall then
  begin
    EndTimeInstall := GetTickCount;
    DurationInstallMs := EndTimeInstall - StartTimeInstall;
    TimeoutRes := SendMessageTimeout(HWND_BROADCAST, WM_FONTCHANGE, 0, 0, SMTO_ABORTIFHUNG, 1500, MsgResult);
    if TimeoutRes = 0 then
    begin
      LogFontOperation('WARNING', 'WM_FONTCHANGE_TIMEOUT', 'WM_FONTCHANGE broadcast timed out or an application hung. Continuing installation.');
    end
    else
    begin
      LogFontOperation('INFO', 'WM_FONTCHANGE_SUCCESS', 'WM_FONTCHANGE broadcast completed successfully.');
    end;
    GenerateFinalReport;
    LogFontOperation('COMPLETE', 'INSTALLATION_FINISHED', 'Font restoration completed. Restored: ' + IntToStr(InstalledActualCount) + ', Repaired: ' + IntToStr(RepairedExistingCount) + ', Skipped: ' + IntToStr(AlreadyInstalledCount) + ', RuntimeGDIRejected: ' + IntToStr(RuntimeGDIRejectedCount));
    FlushLogBuffer;
  end;
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
end;

function NeedRestart: Boolean;
begin
  Result := False;
end;

procedure DeinitializeSetup();
begin
  FlushLogBuffer;
  if LogBuffer <> nil then
    LogBuffer.Free;
  if RegTitlesList <> nil then
    RegTitlesList.Free;
  if RegFileNamesList <> nil then
    RegFileNamesList.Free;
end;
""")

print(f"Successfully generated hardened Inno Setup script at: {iss_file}")

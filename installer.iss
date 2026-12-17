#ifndef MyAppVersion
  #define MyAppVersion "2.5.2"
#endif
#ifndef MyDistDir
  #define MyDistDir "..\_nuitka_out\zapret_manager.dist"
#endif
#ifndef MyOutDir
  #define MyOutDir "..\_release_assets"
#endif

[Setup]
AppId={{7E8B64F2-3C11-4E9B-8A12-9F5B2D4E1A01}
AppName=Unfit Zapret
AppVersion={#MyAppVersion}
AppVerName=Unfit Zapret {#MyAppVersion}
AppPublisher=Unfit (Mist-582)
AppPublisherURL=https://github.com/Mist-582/Unfit-Zapret
AppSupportURL=https://github.com/Mist-582/Unfit-Zapret/issues
AppUpdatesURL=https://github.com/Mist-582/Unfit-Zapret/releases
DefaultDirName={sd}\UnfitZapret
DisableProgramGroupPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir={#MyOutDir}
OutputBaseFilename=Unfit-Zapret-Setup
SetupIconFile=app_icon.ico
UninstallDisplayIcon={app}\Unfit-Zapret.exe
UninstallDisplayName=Unfit Zapret
LicenseFile=LICENSE
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
VersionInfoVersion={#MyAppVersion}.0
VersionInfoCompany=Unfit
VersionInfoProductName=Unfit Zapret
VersionInfoDescription=Unfit Zapret Installer

[Languages]
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Dirs]
Name: "{app}"; Permissions: users-modify

[Files]
Source: "{#MyDistDir}\*"; DestDir: "{app}"; Excludes: "embedded_assets.zip,*.pyc,*__pycache__*"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "bin\winws2.exe"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "bin\winws.exe"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "bin\WinDivert.dll"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "bin\WinDivert64.sys"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "bin\cygwin1.dll"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "bin\*.bin"; DestDir: "{app}\bin"; Flags: ignoreversion
Source: "lua\*.lua"; DestDir: "{app}\lua"; Flags: ignoreversion
Source: "lists\*.txt"; DestDir: "{app}\lists"; Excludes: "*-user.txt"; Flags: ignoreversion
Source: "lists\*.json"; DestDir: "{app}\lists"; Flags: ignoreversion
Source: "lists\*-user.txt"; DestDir: "{app}\lists"; Flags: onlyifdoesntexist
Source: "app_icon.ico"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[InstallDelete]
Type: files; Name: "{userdesktop}\Unfit Zapret.lnk"; Tasks: desktopicon

[Icons]
Name: "{autoprograms}\Unfit Zapret"; Filename: "{app}\Unfit-Zapret.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Unfit Zapret"; Filename: "{app}\Unfit-Zapret.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\Unfit-Zapret.exe"; Description: "{cm:LaunchProgram,Unfit Zapret}"; Flags: nowait postinstall skipifsilent shellexec

[UninstallRun]
Filename: "{app}\Unfit-Zapret.exe"; Parameters: "--stop"; Flags: runhidden; RunOnceId: "StopUnfitZapret"

[Code]
function InitializeSetup(): Boolean;
var
  TmpRunner: String;
  ResultCode: Integer;
begin
  Result := True;
  if CompareText(ExpandConstant('{srcexe}'), ExpandConstant('{sd}\UnfitZapret\Unfit-Zapret.exe')) = 0 then
  begin
    TmpRunner := ExpandConstant('{tmp}\Unfit-Zapret-Setup-run.exe');
    if FileCopy(ExpandConstant('{srcexe}'), TmpRunner, False) then
    begin
      Exec(TmpRunner, '', '', SW_SHOWNORMAL, ewNoWait, ResultCode);
      Result := False;
    end;
  end;
end;

procedure StopZapretAndDriver();
var
  ResultCode: Integer;
begin
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im winws2.exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im winws.exe', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec(ExpandConstant('{sys}\sc.exe'), 'stop WinDivert', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec(ExpandConstant('{sys}\sc.exe'), 'stop WinDivert14', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec(ExpandConstant('{sys}\sc.exe'), 'delete WinDivert', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Exec(ExpandConstant('{sys}\sc.exe'), 'delete WinDivert14', '', SW_HIDE, ewWaitUntilTerminated, ResultCode);
  Sleep(500);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  StopZapretAndDriver();
  Result := '';
end;

function InitializeUninstall(): Boolean;
begin
  StopZapretAndDriver();
  Result := True;
end;

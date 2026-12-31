#define VersionFile FileOpen("version.txt")
#define Version FileRead(VersionFile)
#expr FileClose(VersionFile)
[Setup]
AppId=DataNotebook.Pratik167.AutoDataEvaluation
AppName=DataNotebook
AppVersion={#Version}
SetupMutex=DataNotebook.Setup
AppPublisher=Pratik167
DefaultDirName={localappdata}\Programs\DataNotebook
DefaultGroupName=DataNotebook
DisableProgramGroupPage=yes
AllowNoIcons=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=dist
OutputBaseFilename=DataNotebook-Setup
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\python\pythonw.exe
CloseApplications=yes

[Files]
Source: "app.py"; DestDir: "{app}"
Source: "pipeline.py"; DestDir: "{app}"
Source: "churn.py"; DestDir: "{app}"
Source: "updater.py"; DestDir: "{app}"
Source: "version.txt"; DestDir: "{app}"
Source: "README.md"; DestDir: "{app}"
Source: "build\runtime\cpython-3.13.17-windows-x86_64-none\*"; DestDir: "{app}\python"; Flags: recursesubdirs; Excludes: "__pycache__,*.pyc,include,libs,Scripts,Lib\site-packages\share"
Source: "build\codex\*"; DestDir: "{app}\codex"; Flags: recursesubdirs

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Icons]
Name: "{autoprograms}\DataNotebook"; Filename: "{app}\python\pythonw.exe"; Parameters: "-s ""{app}\app.py"""; WorkingDir: "{app}"
Name: "{autodesktop}\DataNotebook"; Filename: "{app}\python\pythonw.exe"; Parameters: "-s ""{app}\app.py"""; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: "-s ""{app}\app.py"""; WorkingDir: "{app}"; Description: "Launch DataNotebook"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\__pycache__"

[Code]
function InitializeSetup(): Boolean;
var
  Attempts: Integer;
begin
  if ExpandConstant('{param:UPDATE|0}') = '1' then begin
    { Wait for the launching interpreter and any other instances to release files. }
    for Attempts := 1 to 100 do begin
      if not CheckForMutexes('DataNotebook.Running') then break;
      Sleep(100);
    end;
  end;
  Result := not CheckForMutexes('DataNotebook.Running');
  if not Result and not WizardSilent then
    MsgBox('Close DataNotebook before installing.', mbInformation, MB_OK);
end;

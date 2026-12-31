[Setup]
AppId=DataNotebook.Pratik167.AutoDataEvaluation
AppName=DataNotebook
AppVersion=1.1.0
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

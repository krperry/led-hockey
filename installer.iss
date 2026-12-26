; Inno Setup script. Run build.ps1, which compiles the game first.
#ifndef AppVersion
  #define AppVersion "1.2.0"
#endif

[Setup]
AppId={{B9CA5335-156D-55FA-B016-6E58C3D846C7}
AppName=LED Hockey
AppVersion={#AppVersion}
AppVerName=LED Hockey {#AppVersion}
DefaultDirName={autopf}\LED Hockey
DefaultGroupName=LED Hockey
DisableProgramGroupPage=yes
; Installs for the current user, so no administrator password is needed.
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=dist
OutputBaseFilename=LEDHockeySetup-{#AppVersion}
UninstallDisplayIcon={app}\LEDHockey.exe
SetupIconFile=assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Put a shortcut on the &desktop"

[InstallDelete]
; Clear the old version's libraries when upgrading.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "dist\LEDHockey\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autoprograms}\LED Hockey"; Filename: "{app}\LEDHockey.exe"
Name: "{autodesktop}\LED Hockey"; Filename: "{app}\LEDHockey.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\LEDHockey.exe"; Description: "&Play LED Hockey now"; Flags: nowait postinstall skipifsilent

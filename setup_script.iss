[Setup]
AppName=Media Resizer for Google Slides
AppVersion=1.0
DefaultDirName={autopf}\MediaResizer
DefaultGroupName=Media Resizer
OutputDir=installer_output
OutputBaseFilename=MediaResizer_Setup_v1.0
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
SetupIconFile=logo.ico

[Files]
Source: "dist\appinst\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "logo.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Media Resizer"; Filename: "{app}\appinst.exe"; IconFilename: "{app}\logo.ico"
Name: "{autodesktop}\Media Resizer"; Filename: "{app}\appinst.exe"; IconFilename: "{app}\logo.ico"

[Registry]
; Context Menu for Images (.jpg, .jpeg, .png)
Root: HKCR; Subkey: "SystemFileAssociations\.jpg\shell\MediaResizer"; ValueType: string; ValueData: "Convert to GIF (Media Resizer)"; Flags: uninsdeletekey
Root: HKCR; Subkey: "SystemFileAssociations\.jpg\shell\MediaResizer\command"; ValueType: string; ValueData: """{app}\appinst.exe"" ""%1"""

Root: HKCR; Subkey: "SystemFileAssociations\.jpeg\shell\MediaResizer"; ValueType: string; ValueData: "Convert to GIF (Media Resizer)"; Flags: uninsdeletekey
Root: HKCR; Subkey: "SystemFileAssociations\.jpeg\shell\MediaResizer\command"; ValueType: string; ValueData: """{app}\appinst.exe"" ""%1"""

Root: HKCR; Subkey: "SystemFileAssociations\.png\shell\MediaResizer"; ValueType: string; ValueData: "Convert to GIF (Media Resizer)"; Flags: uninsdeletekey
Root: HKCR; Subkey: "SystemFileAssociations\.png\shell\MediaResizer\command"; ValueType: string; ValueData: """{app}\appinst.exe"" ""%1"""

; Context Menu for Videos (.mp4)
Root: HKCR; Subkey: "SystemFileAssociations\.mp4\shell\MediaResizer"; ValueType: string; ValueData: "Convert to GIF (Media Resizer)"; Flags: uninsdeletekey
Root: HKCR; Subkey: "SystemFileAssociations\.mp4\shell\MediaResizer\command"; ValueType: string; ValueData: """{app}\appinst.exe"" ""%1"""

; Context Menu for GIFs (.gif)
Root: HKCR; Subkey: "SystemFileAssociations\.gif\shell\MediaResizer"; ValueType: string; ValueData: "Optimize GIF (Media Resizer)"; Flags: uninsdeletekey
Root: HKCR; Subkey: "SystemFileAssociations\.gif\shell\MediaResizer\command"; ValueType: string; ValueData: """{app}\appinst.exe"" ""%1"""


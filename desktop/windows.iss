[Setup]
AppId=GarallahAcademicEWS
AppName=Academic Early Warning System
AppVersion=1.0
AppPublisher=Garallah ibn Yasser Alshami and Ali Muneer Abdulmughni
DefaultDirName={localappdata}\Programs\AcademicEWS
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=..\dist
OutputBaseFilename=AcademicEWS-Setup-x64
Compression=lzma2/fast
SolidCompression=no
[Files]
Source: "..\stage\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{userdesktop}\Academic Early Warning System"; Filename: "{app}\python\python.exe"; Parameters: """{app}\start.py"""; WorkingDir: "{app}"
Name: "{userprograms}\Academic Early Warning System"; Filename: "{app}\python\python.exe"; Parameters: """{app}\start.py"""; WorkingDir: "{app}"

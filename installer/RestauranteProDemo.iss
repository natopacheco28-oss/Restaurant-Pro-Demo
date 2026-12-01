; Instalador de Restaurante Pro DEMO (Inno Setup 6).
;
; Lo compila el CI (.github/workflows/build-demo.yml) a partir de la carpeta
; que genera PyInstaller (dist\RestauranteProDemo). Corre como ADMINISTRADOR
; para poder crear las reglas del Firewall de Windows sin preguntar después.
;
; Las reglas son EXACTAMENTE las de app/core/network/firewall.py
; (netsh_add_args / netsh_delete_args); tests/test_firewall.py comprueba que
; coinciden. Nunca se desactiva el firewall.
;
; Programa portable: los datos (data\, backups\) viven junto al .exe, por
; eso se instala en C:\RestauranteProDemo (escribible) y no en Archivos de
; programa. Desinstalar NO borra data\ ni backups\ (ni el registro de la
; prueba de 7 días que vive en el perfil de usuario / registro de Windows).

#ifndef MyAppVersion
  #define MyAppVersion "0.0.0"
#endif

[Setup]
AppId={{7A4C3D2E-9B5E-4A6C-8D8F-3E2B1C0A8D46}
AppName=Restaurante Pro Demo
AppVersion={#MyAppVersion}
AppPublisher=Nathanael Pacheco
DefaultDirName={sd}\RestauranteProDemo
DisableProgramGroupPage=yes
PrivilegesRequired=admin
OutputDir=..\dist\installer
OutputBaseFilename=RestauranteProDemo-Setup
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\RestauranteProDemo.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: firewall; Description: "Permitir que los teléfonos se conecten a esta PC"
Name: desktopicon; Description: "Crear acceso directo en el escritorio"

[Dirs]
Name: "{app}"; Permissions: users-modify

[Files]
Source: "..\dist\RestauranteProDemo\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Restaurante Pro Demo"; Filename: "{app}\RestauranteProDemo.exe"
Name: "{autodesktop}\Restaurante Pro Demo"; Filename: "{app}\RestauranteProDemo.exe"; Tasks: desktopicon

[Run]
; primero se borran las reglas con el mismo nombre (reinstalar no duplica) y
; las de la versión con detección automática (mDNS/broadcast), que ya no se usan
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro"""; Flags: runhidden; Tasks: firewall; StatusMsg: "Configurando el firewall..."
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro TCP"""; Flags: runhidden; Tasks: firewall; StatusMsg: "Configurando el firewall..."
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro mDNS"""; Flags: runhidden; StatusMsg: "Configurando el firewall..."
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro broadcast"""; Flags: runhidden; StatusMsg: "Configurando el firewall..."
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall add rule name=""Restaurant Pro"" program=""{app}\RestauranteProDemo.exe"" dir=in action=allow enable=yes profile=private,public remoteip=LocalSubnet,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16"; Flags: runhidden; Tasks: firewall; StatusMsg: "Permitiendo que los teléfonos se conecten..."
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall add rule name=""Restaurant Pro TCP"" protocol=TCP localport=5510-5515 dir=in action=allow enable=yes profile=private,public remoteip=LocalSubnet,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16"; Flags: runhidden; Tasks: firewall; StatusMsg: "Permitiendo que los teléfonos se conecten..."
Filename: "{app}\RestauranteProDemo.exe"; Description: "Abrir Restaurante Pro Demo"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro"""; Flags: runhidden; RunOnceId: "fw0"
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro TCP"""; Flags: runhidden; RunOnceId: "fw1"
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro mDNS"""; Flags: runhidden; RunOnceId: "fw2"
Filename: "{sys}\netsh.exe"; Parameters: "advfirewall firewall delete rule name=""Restaurant Pro broadcast"""; Flags: runhidden; RunOnceId: "fw3"

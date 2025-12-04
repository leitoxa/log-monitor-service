; Inno Setup Script for Log Monitor Service
; Создание инсталлятора для Windows

#define MyAppName "Log Monitor Service"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Your Company"
#define MyAppURL "https://github.com/yourusername/log-monitor-service"
#define MyAppExeName "LogMonitorService.exe"

[Setup]
; Основные настройки
AppId={{A8B9C0D1-E2F3-4A5B-6C7D-8E9F0A1B2C3D}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\LogMonitorService
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=LICENSE
OutputDir=output
OutputBaseFilename=LogMonitorService-Setup-v{#MyAppVersion}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64

; Иконка (если есть)
;SetupIconFile=icon.ico

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked
Name: "startmenu"; Description: "Create Start Menu shortcut"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkablealone

[Files]
; Главный исполняемый файл
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

; Конфигурация и скрипты
Source: "config.json"; DestDir: "{app}"; Flags: ignoreversion confirmoverwrite
Source: "install_service.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "uninstall_service.bat"; DestDir: "{app}"; Flags: ignoreversion
Source: "start_web.bat"; DestDir: "{app}"; Flags: ignoreversion

; Документация
Source: "README.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion

; Веб-интерфейс
Source: "templates\*"; DestDir: "{app}\templates"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "static\*"; DestDir: "{app}\static"; Flags: ignoreversion recursesubdirs createallsubdirs

; Создать пустую папку для логов
Source: "Logs\.gitkeep"; DestDir: "{app}\Logs"; Flags: ignoreversion

[Icons]
; Ярлык для веб-интерфейса
Name: "{group}\{#MyAppName} Web Interface"; Filename: "{app}\start_web.bat"; IconFilename: "{sys}\shell32.dll"; IconIndex: 13

; Ярлык для установки службы
Name: "{group}\Install Service"; Filename: "{app}\install_service.bat"; IconFilename: "{sys}\shell32.dll"; IconIndex: 77

; Ярлык для удаления службы
Name: "{group}\Uninstall Service"; Filename: "{app}\uninstall_service.bat"; IconFilename: "{sys}\shell32.dll"; IconIndex: 131

; Документация
Name: "{group}\README"; Filename: "{app}\README.md"

; Удаление
Name: "{group}\{cm:UninstallProgram,{#MyAppName}}"; Filename: "{uninstallexe}"

; Desktop shortcut
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\start_web.bat"; Tasks: desktopicon

[Run]
; Предложить открыть веб-интерфейс после установки
Filename: "{app}\start_web.bat"; Description: "Launch Web Interface"; Flags: postinstall shellexec skipifsilent

; Предложить установить службу
Filename: "{app}\install_service.bat"; Description: "Install as Windows Service (requires Admin)"; Flags: postinstall shellexec skipifsilent unchecked

[UninstallRun]
; Удалить службу при деинсталляции
Filename: "{app}\uninstall_service.bat"; RunOnceId: "UninstallService"; Flags: runhidden

[Code]
// Проверка наличия .NET Framework (если нужно)
function InitializeSetup(): Boolean;
begin
  Result := True;
end;

// Сообщение после установки
procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    MsgBox('Installation completed successfully!' + #13#10#13#10 + 
           'Next steps:' + #13#10 +
           '1. Edit config.json with your Telegram credentials' + #13#10 +
           '2. Run "Install Service" to install as Windows Service' + #13#10 +
           '3. Or run "Web Interface" to manage via browser', 
           mbInformation, MB_OK);
  end;
end;

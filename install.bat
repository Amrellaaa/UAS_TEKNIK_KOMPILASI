@echo off
setlocal EnableDelayedExpansion
chcp 65001 >nul 2>&1

:: ============================================================
::   INSTALLER KOMPILER MINI BASO BENGKULU v1.0.0
::   Untuk Windows 11
:: ============================================================

title Installer Kompiler Baso Bengkulu

echo.
echo  ╔══════════════════════════════════════════════════════════╗
echo  ║      INSTALLER KOMPILER MINI BASO BENGKULU v1.0.0        ║
echo  ║      Untuk Windows 11                                    ║
echo  ╚══════════════════════════════════════════════════════════╝
echo.

:: ─── CEK ADMIN ───────────────────────────────────────────────
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo  [!] Installer ini butuh hak Administrator.
    echo  [!] Klik kanan file ini, pilih "Run as administrator".
    echo.
    pause
    exit /b 1
)

echo  [✓] Hak Administrator terdeteksi
echo.

:: ─── CEK PYTHON ──────────────────────────────────────────────
echo  [*] Memerikso Python...
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo  [✗] Python tidak ditemukan di sistem ini!
    echo.
    echo  Caro install Python:
    echo    1. Buko browser, pergi ke https://www.python.org/downloads/
    echo    2. Download Python 3.10 atau yang lebih baru
    echo    3. Jalankan installer, centang "Add Python to PATH"
    echo    4. Jalankan installer ini lagi setelah Python terinstall
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo  [✓] %PYTHON_VER% ditemukan
echo.

:: ─── TENTUKAN FOLDER INSTALASI ───────────────────────────────
set INSTALL_DIR=%ProgramFiles%\KompilerBengkulu
echo  [*] Folder instalasi: %INSTALL_DIR%
echo.

:: ─── KONFIRMASI ──────────────────────────────────────────────
echo  Kompiler Baso Bengkulu akan diinstall dengan:
echo    - Folder  : %INSTALL_DIR%
echo    - Perintah: bengkuluc (biso dipakai dari mano sajo)
echo    - Shortcut: Desktop dan Start Menu
echo.
set /p KONFIRMASI="  Lanjutkan instalasi? (Y/N): "
if /i "!KONFIRMASI!" neq "Y" (
    echo.
    echo  Instalasi dibatalkan.
    pause
    exit /b 0
)
echo.

:: ─── BUAT FOLDER INSTALASI ───────────────────────────────────
echo  [*] Membuat folder instalasi...
if exist "%INSTALL_DIR%" (
    echo  [*] Folder sudah ado, menghapus file lamo...
    rmdir /s /q "%INSTALL_DIR%"
)
mkdir "%INSTALL_DIR%"
if %errorLevel% neq 0 (
    echo  [✗] Gagal membuat folder: %INSTALL_DIR%
    pause
    exit /b 1
)
echo  [✓] Folder instalasi dibuat

:: ─── SALIN FILE KOMPILER ─────────────────────────────────────
echo  [*] Menyalin file kompiler...

set SOURCE_DIR=%~dp0kompiler_bengkulu

:: Cek apakah folder kompiler_bengkulu ado
if not exist "%SOURCE_DIR%" (
    set SOURCE_DIR=%~dp0
)

set FILES=lexer.py parser.py ast_nodes.py semantic.py optimizer.py code_generator.py compiler.py contoh.bengkulu DOKUMENTASI.md

for %%f in (%FILES%) do (
    if exist "%SOURCE_DIR%%%f" (
        copy /y "%SOURCE_DIR%%%f" "%INSTALL_DIR%\" >nul
        echo  [✓] Menyalin %%f
    ) else (
        echo  [!] File %%f tidak ditemukan, dilewati
    )
)

:: ─── BUAT LAUNCHER bengkuluc.bat ─────────────────────────────
echo  [*] Membuat launcher bengkuluc...
(
    echo @echo off
    echo :: Launcher Kompiler Baso Bengkulu
    echo if "%%~1"=="" ^(
    echo     python "%INSTALL_DIR%\compiler.py"
    echo ^) else ^(
    echo     python "%INSTALL_DIR%\compiler.py" %%*
    echo ^)
) > "%INSTALL_DIR%\bengkuluc.bat"
echo  [✓] Launcher bengkuluc.bat dibuat

:: ─── BUAT LAUNCHER bengkuluc.cmd (cadangan) ──────────────────
(
    echo @echo off
    echo python "%INSTALL_DIR%\compiler.py" %%*
) > "%INSTALL_DIR%\bengkuluc.cmd"

:: ─── DAFTARKAN KE PATH SYSTEM ────────────────────────────────
echo  [*] Menambahkan bengkuluc ke PATH sistem...

:: Baco PATH sekarang
for /f "tokens=2*" %%a in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path 2^>nul') do set SYS_PATH=%%b

:: Cek apakah sudah ado
echo !SYS_PATH! | find /i "%INSTALL_DIR%" >nul
if %errorLevel% equ 0 (
    echo  [✓] Folder sudah ado di PATH
) else (
    :: Tambahkan ke PATH
    setx /M PATH "%INSTALL_DIR%;!SYS_PATH!" >nul 2>&1
    if %errorLevel% equ 0 (
        echo  [✓] Folder ditambahkan ke PATH sistem
    ) else (
        echo  [!] Gagal menambah PATH otomatis, cubo manual
    )
)

:: ─── DAFTARKAN EKSTENSI .bengkulu ────────────────────────────
echo  [*] Mendaftarkan ekstensi .bengkulu...

reg add "HKCR\.bengkulu" /ve /t REG_SZ /d "BahasaBengkuluFile" /f >nul 2>&1
reg add "HKCR\BahasaBengkuluFile" /ve /t REG_SZ /d "File Program Baso Bengkulu" /f >nul 2>&1
reg add "HKCR\BahasaBengkuluFile\DefaultIcon" /ve /t REG_SZ /d "%SystemRoot%\System32\imageres.dll,-69" /f >nul 2>&1
reg add "HKCR\BahasaBengkuluFile\shell\open\command" /ve /t REG_SZ /d "cmd.exe /k python \"%INSTALL_DIR%\compiler.py\" \"%%1\"" /f >nul 2>&1
reg add "HKCR\BahasaBengkuluFile\shell\Compile\command" /ve /t REG_SZ /d "cmd.exe /k python \"%INSTALL_DIR%\compiler.py\" \"%%1\"" /f >nul 2>&1

echo  [✓] Ekstensi .bengkulu didaftarkan (double-click file .bengkulu langsung dicompile)

:: ─── BUAT SHORTCUT DESKTOP ───────────────────────────────────
echo  [*] Membuat shortcut Desktop...

set SHORTCUT_DESKTOP=%PUBLIC%\Desktop\Kompiler Baso Bengkulu.lnk
set VBS_TEMP=%TEMP%\make_shortcut.vbs

(
    echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
    echo sLinkFile = "%SHORTCUT_DESKTOP%"
    echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
    echo oLink.TargetPath = "cmd.exe"
    echo oLink.Arguments = "/k python ""%INSTALL_DIR%\compiler.py"""
    echo oLink.WorkingDirectory = "%INSTALL_DIR%"
    echo oLink.Description = "Kompiler Mini Baso Bengkulu"
    echo oLink.IconLocation = "%SystemRoot%\System32\imageres.dll, 69"
    echo oLink.Save
) > "%VBS_TEMP%"

cscript //nologo "%VBS_TEMP%" >nul 2>&1
del "%VBS_TEMP%" >nul 2>&1

if exist "%SHORTCUT_DESKTOP%" (
    echo  [✓] Shortcut Desktop dibuat
) else (
    echo  [!] Shortcut Desktop gagal dibuat
)

:: ─── BUAT SHORTCUT START MENU ────────────────────────────────
echo  [*] Membuat shortcut Start Menu...

set START_MENU=%ProgramData%\Microsoft\Windows\Start Menu\Programs\Kompiler Baso Bengkulu
mkdir "%START_MENU%" >nul 2>&1

set SHORTCUT_START=%START_MENU%\Kompiler Baso Bengkulu.lnk
set VBS_TEMP2=%TEMP%\make_shortcut2.vbs

(
    echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
    echo sLinkFile = "%SHORTCUT_START%"
    echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
    echo oLink.TargetPath = "cmd.exe"
    echo oLink.Arguments = "/k python ""%INSTALL_DIR%\compiler.py"""
    echo oLink.WorkingDirectory = "%INSTALL_DIR%"
    echo oLink.Description = "Kompiler Mini Baso Bengkulu"
    echo oLink.IconLocation = "%SystemRoot%\System32\imageres.dll, 69"
    echo oLink.Save
) > "%VBS_TEMP2%"

cscript //nologo "%VBS_TEMP2%" >nul 2>&1
del "%VBS_TEMP2%" >nul 2>&1

:: Shortcut uninstaller di Start Menu
set SHORTCUT_UNINST=%START_MENU%\Uninstall Kompiler Baso Bengkulu.lnk
set VBS_TEMP3=%TEMP%\make_shortcut3.vbs
(
    echo Set oWS = WScript.CreateObject^("WScript.Shell"^)
    echo sLinkFile = "%SHORTCUT_UNINST%"
    echo Set oLink = oWS.CreateShortcut^(sLinkFile^)
    echo oLink.TargetPath = "cmd.exe"
    echo oLink.Arguments = "/k ""%INSTALL_DIR%\uninstall.bat"""
    echo oLink.WorkingDirectory = "%INSTALL_DIR%"
    echo oLink.Description = "Uninstall Kompiler Baso Bengkulu"
    echo oLink.Save
) > "%VBS_TEMP3%"
cscript //nologo "%VBS_TEMP3%" >nul 2>&1
del "%VBS_TEMP3%" >nul 2>&1

echo  [✓] Shortcut Start Menu dibuat

:: ─── DAFTARKAN KE REGISTRY (Programs & Features) ─────────────
echo  [*] Mendaftarkan di Programs ^& Features...

set REG_UNINST=HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\KompilerBahasaBengkulu
reg add "%REG_UNINST%" /v "DisplayName" /t REG_SZ /d "Kompiler Mini Baso Bengkulu" /f >nul
reg add "%REG_UNINST%" /v "DisplayVersion" /t REG_SZ /d "1.0.0" /f >nul
reg add "%REG_UNINST%" /v "Publisher" /t REG_SZ /d "Kompiler Bengkulu Project" /f >nul
reg add "%REG_UNINST%" /v "InstallLocation" /t REG_SZ /d "%INSTALL_DIR%" /f >nul
reg add "%REG_UNINST%" /v "UninstallString" /t REG_SZ /d "\"%INSTALL_DIR%\uninstall.bat\"" /f >nul
reg add "%REG_UNINST%" /v "NoModify" /t REG_DWORD /d 1 /f >nul
reg add "%REG_UNINST%" /v "NoRepair" /t REG_DWORD /d 1 /f >nul
echo  [✓] Terdaftar di Programs ^& Features

:: ─── BUAT UNINSTALLER ────────────────────────────────────────
echo  [*] Membuat uninstaller...
(
    echo @echo off
    echo chcp 65001 ^>nul 2^>^&1
    echo title Uninstall Kompiler Baso Bengkulu
    echo echo.
    echo echo  Uninstall Kompiler Mini Baso Bengkulu
    echo echo  =========================================
    echo echo.
    echo net session ^>nul 2^>^&1
    echo if %%errorLevel%% neq 0 ^(
    echo     echo  [!] Butuh hak Administrator. Klik kanan, Run as administrator.
    echo     pause
    echo     exit /b 1
    echo ^)
    echo set /p KONFIRMASI="  Yakin mau uninstall? (Y/N): "
    echo if /i "%%KONFIRMASI%%" neq "Y" ^( pause ^& exit /b 0 ^)
    echo echo.
    echo echo  [*] Menghapus file kompiler...
    echo rmdir /s /q "%INSTALL_DIR%" ^>nul 2^>^&1
    echo echo  [*] Menghapus ekstensi .bengkulu...
    echo reg delete "HKCR\.bengkulu" /f ^>nul 2^>^&1
    echo reg delete "HKCR\BahasaBengkuluFile" /f ^>nul 2^>^&1
    echo echo  [*] Menghapus dari Programs ^& Features...
    echo reg delete "%REG_UNINST%" /f ^>nul 2^>^&1
    echo echo  [*] Menghapus shortcut...
    echo del /f /q "%SHORTCUT_DESKTOP%" ^>nul 2^>^&1
    echo rmdir /s /q "%START_MENU%" ^>nul 2^>^&1
    echo echo  [*] Menghapus dari PATH...
    echo for /f "tokens=2*" %%%%a in ^('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path 2^^^>nul'^) do set OLD_PATH=%%%%b
    echo set NEW_PATH=%%OLD_PATH:%INSTALL_DIR%;=%%
    echo setx /M PATH "%%NEW_PATH%%" ^>nul 2^>^&1
    echo echo.
    echo echo  [✓] Kompiler Baso Bengkulu sudah diuninstall.
    echo echo  [✓] Terima kasih sudah menggunakan Kompiler Baso Bengkulu!
    echo echo.
    echo pause
) > "%INSTALL_DIR%\uninstall.bat"
echo  [✓] Uninstaller dibuat

:: ─── SELESAI ─────────────────────────────────────────────────
echo.
echo  ============================================================
echo  [✓] INSTALASI BERHASIL!
echo  ============================================================
echo.
echo  Cara menggunakan:
echo    1. Buka Command Prompt / PowerShell baru
echo    2. Ketik: bengkuluc              (mode interaktif)
echo    3. Ketik: bengkuluc program.bengkulu  (jalankan file)
echo    4. Atau double-click file .bengkulu langsung
echo.
echo  Folder instalasi  : %INSTALL_DIR%
echo  Shortcut Desktop  : Kompiler Baso Bengkulu
echo  Shortcut Start    : Start Menu ^> Kompiler Baso Bengkulu
echo.
echo  Terima kasih sudah menginstall Kompiler Baso Bengkulu!
echo.

set /p BUKA="  Mau mencoba bengkuluc sekarang? (Y/N): "
if /i "!BUKA!"=="Y" (
    start cmd /k "python "%INSTALL_DIR%\compiler.py""
)

pause
endlocal

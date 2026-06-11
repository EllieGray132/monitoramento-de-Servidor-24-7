@echo off
chcp 65001 > nul
setlocal

title Build Monitoramento_Filezilla - Executável Final

echo ==========================================
echo 🚀 Build do executável - Monitoramento_Filezilla
echo ==========================================

echo.
echo [1/3] Verificando Python...
py --version
if errorlevel 1 (
    echo ❌ Python não encontrado
    pause
    exit /b 1
)

echo.
echo [2/3] Limpando builds anteriores...
rmdir /s /q build dist 2>nul
del Monitoramento_Filezilla.spec 2>nul

REM 4. Configura ícone
set "ICON_OPTION="
if exist "icon.ico" (
    set "ICON_OPTION=--icon=icon.ico"
    echo ✅ Ícone personalizado ativado
)

echo.
echo [3/3] Compilando executável (ONEFILE)...

py -m PyInstaller ^
 --onedir ^
 --noconsole ^
 --name Monitoramento_Filezilla ^
 %ICON_OPTION% ^
 --hidden-import=customtkinter ^
 --hidden-import=PIL ^
 --collect-all customtkinter ^
 --collect-all PIL ^
 main.py

echo.
if exist "dist\Monitoramento_Filezilla.exe" (
    echo ✅ SUCESSO!
    echo.
    echo 📍 Executável criado em:
    echo %CD%\dist\Monitoramento_Filezilla.exe
    echo.
    echo 💡 Este arquivo pode ser copiado para QUALQUER PC Windows
    echo 💡 Não precisa Python, VSCode ou bibliotecas instaladas
) else (
    echo ❌ FALHA NA COMPILAÇÃO
)

pause
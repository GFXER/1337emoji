@echo off
rem 1337emoji installer (Windows): Premiere Pro + After Effects panel
setlocal
cd /d "%~dp0"
set "DST=%APPDATA%\Adobe\CEP\extensions"
echo Installing 1337emoji...
if not exist "%DST%" mkdir "%DST%"
if exist "%DST%\com.cheats1337.emoji" rmdir /s /q "%DST%\com.cheats1337.emoji"
xcopy "com.cheats1337.emoji" "%DST%\com.cheats1337.emoji\" /e /i /q /y >nul
if errorlevel 1 (
  echo Copy failed. Close Premiere Pro / After Effects and run this again.
  pause
  exit /b 1
)
rem remove the "downloaded from the internet" mark so ffmpeg.exe can start
rem (path read from $env:APPDATA inside PowerShell, so a user name with an apostrophe can't break the quoting)
powershell -NoProfile -ExecutionPolicy Bypass -Command "Get-ChildItem -LiteralPath (Join-Path $env:APPDATA 'Adobe\CEP\extensions\com.cheats1337.emoji') -Recurse | Unblock-File" >nul 2>&1
rem unsigned panel: allow it to load (CEP 9-13 = Premiere/AE 2019-2026)
for %%v in (9 10 11 12 13) do reg add "HKCU\Software\Adobe\CSXS.%%v" /v PlayerDebugMode /t REG_SZ /d 1 /f >nul
echo [OK] Panel installed to: %DST%\com.cheats1337.emoji
"%DST%\com.cheats1337.emoji\bin\ffmpeg.exe" -version >nul 2>&1
if errorlevel 1 (
  echo [!] The bundled ffmpeg did not start. Install ffmpeg once with:  winget install Gyan.FFmpeg
) else (
  echo [OK] ffmpeg ready
)
echo.
echo Now restart Premiere Pro / After Effects and open: Window ^> Extensions ^> 1337emoji
pause

@echo off
echo.
echo ================================================
echo   Installing SBT (Scala Build Tool)
echo ================================================
echo.

echo [1/3] Downloading SBT installer...
powershell -Command "Invoke-WebRequest https://github.com/sbt/sbt/releases/download/v1.9.7/sbt-1.9.7.msi -OutFile sbt-installer.msi"

echo [2/3] Installing SBT...
msiexec /i sbt-installer.msi /quiet

echo [3/3] Cleaning up...
del sbt-installer.msi

echo.
echo ================================================
echo   SBT Installation Complete!
echo ================================================
echo.
echo To verify installation, open a NEW command prompt and run:
echo    sbt --version
echo.
echo Then start the real Spark backend with:
echo    cd Backend
echo    sbt run
echo.
pause
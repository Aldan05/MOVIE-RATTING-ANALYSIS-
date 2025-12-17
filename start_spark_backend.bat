@echo off
REM Start only the Scala Spark Backend
REM Useful for testing backend separately

echo.
echo ================================================
echo   Starting Spark Backend Only
echo ================================================
echo.

cd /d "%~dp0\Backend"

REM Check if Java is installed
where java >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Java is not installed or not in PATH!
    echo Please install Java JDK 8 or 11 first.
    pause
    exit /b 1
)

REM Check if SBT is installed
where sbt >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: SBT is not installed or not in PATH!
    echo Please install SBT from: https://www.scala-sbt.org/download.html
    pause
    exit /b 1
)

echo [INFO] Starting Scala Spark Backend...
echo [INFO] Compiling and running MovieServer.scala
echo [INFO] This may take 10-20 seconds on first run...
echo.

sbt run

echo.
echo Backend stopped.
pause

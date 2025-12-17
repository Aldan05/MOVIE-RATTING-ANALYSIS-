@echo off
echo.
echo ================================================
echo   Building Standalone JAR for Spark Application
echo ================================================
echo.

cd /d "%~dp0"

echo Checking for SBT...
where sbt >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: SBT is not installed!
    echo.
    echo Please run install_sbt.bat first to install SBT
    echo Then run this script again
    echo.
    pause
    exit /b 1
)

echo.
echo Adding assembly plugin for creating fat JAR...
echo.
echo addSbtPlugin("com.eed3si9n" % "sbt-assembly" % "2.1.1") > project\assembly.sbt

echo.
echo Creating project directory structure...
echo.
mkdir project 2>nul

echo.
echo Building standalone JAR...
echo This may take several minutes on first run as it downloads dependencies
echo.

sbt assembly

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Build failed!
    echo Check your Java installation and internet connection
    pause
    exit /b 1
)

echo.
echo ================================================
echo   Standalone JAR Build Complete!
echo ================================================
echo.
echo The JAR file has been created in:
echo   target\scala-2.13\movieanalytics-assembly-1.0.jar
echo.
echo To run the application:
echo   java -jar target\scala-2.13\movieanalytics-assembly-1.0.jar
echo.
echo This will start:
echo   - Apache Spark engine
echo   - REST API server on port 8080
echo   - Spark Web UI on port 4040
echo.
pause
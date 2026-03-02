@echo off
echo ========================================
echo    GitHub Repository Setup
echo ========================================
echo.

echo Step 1: Check Git installation...
git --version >nul 2>&1
if errorlevel 1 (
    echo [Result] Git not installed
    echo.
    echo Please install Git from: https://git-scm.com/download/win
    echo.
    echo After installation, please run this script again
    start https://git-scm.com/download/win
    pause
    exit /b 1
) else (
    echo [Result] Git installed
    git --version
)

echo.
echo Step 2: Check GitHub CLI installation...
gh --version >nul 2>&1
if errorlevel 1 (
    echo [Result] GitHub CLI not installed
    echo.
    echo Please install GitHub CLI from: https://cli.github.com/
    echo.
    echo After installation, please run this script again
    start https://cli.github.com/
    pause
    exit /b 1
) else (
    echo [Result] GitHub CLI installed
    gh --version
)

echo.
echo Step 3: Check GitHub login status...
gh auth status >nul 2>&1
if errorlevel 1 (
    echo [Result] Not logged in to GitHub, opening login page...
    gh auth login
    if errorlevel 1 (
        echo [Error] GitHub login failed
        pause
        exit /b 1
    )
) else (
    echo [Result] Logged in to GitHub
)

echo.
echo Step 4: Initialize Git repository...
git init >nul 2>&1
if errorlevel 1 (
    echo [Warning] Git repository might already exist
) else (
    echo [Result] Git repository initialized
)

echo.
echo Step 5: Add files to Git...
git add .
if errorlevel 1 (
    echo [Error] Failed to add files
    pause
    exit /b 1
) else (
    echo [Result] Files added successfully
)

echo.
echo Step 6: Commit changes...
git commit -m "Initial commit: AQI spatial analysis project"
if errorlevel 1 (
    echo [Error] Commit failed, possibly due to missing user info
    echo.
    echo Please run these commands to set Git user info:
    echo git config --global user.name "Your Name"
    echo git config --global user.email "your.email@example.com"
    pause
    exit /b 1
) else (
    echo [Result] Commit successful
)

echo.
echo Step 7: Create GitHub repository...
gh repo create aqi-analysis --public --push --source=. --description="AQI Spatial Analysis Project - Taiwan Air Quality Monitoring and Spatial Distance Analysis"
if errorlevel 1 (
    echo [Error] GitHub repository creation failed
    pause
    exit /b 1
) else (
    echo [Result] GitHub repository created successfully
)

echo.
echo ========================================
echo    Setup Complete!
echo ========================================
echo.
echo Your project has been successfully uploaded to GitHub:
echo Repository name: aqi-analysis
echo URL: https://github.com/YOUR_USERNAME/aqi-analysis
echo.
echo Project includes:
echo - AQI data fetching and visualization
echo - Spatial distance analysis
echo - Interactive maps
echo - Complete documentation and guides
echo.
echo Thank you for using AQI Spatial Analysis Project!
echo.
pause

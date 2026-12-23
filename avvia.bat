@echo off
rem Avvia il sito in locale (http://localhost:1313/) e l editor (http://localhost:1313/admin/).
cd /d %~dp0
where hugo >nul 2>nul || (echo Hugo non trovato: vedi README.md, passo 1. & pause & exit /b 1)
where npx >nul 2>nul && start "Editor Decap" cmd /c npx --yes decap-server
hugo server --disableFastRender

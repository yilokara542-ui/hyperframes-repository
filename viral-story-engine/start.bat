@echo off
cd /d "%~dp0"
docker info >nul 2>&1 || (echo Docker Desktop laeuft nicht. Bitte installieren oder oeffnen: https://www.docker.com & pause & exit /b 1)
if not exist .env copy .env.example .env >nul
docker compose up -d --build --wait || (echo Der Start ist fehlgeschlagen. Details: docker compose logs & pause & exit /b 1)
start http://localhost:3000

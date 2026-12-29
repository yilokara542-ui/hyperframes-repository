#!/bin/sh
# Startet alles und öffnet die Oberfläche (macOS und Linux)
cd "$(dirname "$0")" || exit 1
command -v docker >/dev/null || { echo "Docker fehlt. Bitte zuerst Docker Desktop installieren: https://www.docker.com"; exit 1; }
docker info >/dev/null 2>&1 || { echo "Docker läuft nicht. Bitte Docker Desktop öffnen und noch einmal starten."; exit 1; }
[ -f .env ] || cp .env.example .env
docker compose up -d --build --wait || { echo "Der Start ist fehlgeschlagen. Details: docker compose logs"; exit 1; }
echo "Fertig: http://localhost:3000"
(command -v open >/dev/null && open http://localhost:3000) || (command -v xdg-open >/dev/null && xdg-open http://localhost:3000) || true

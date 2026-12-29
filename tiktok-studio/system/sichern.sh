#!/bin/bash
# Packt Regeln und Systemcode in eine Plugin-Datei zum dauerhaften Speichern im Claude-Konto
set -e
Q="$(cd "$(dirname "$0")" && pwd)"; P="${1:-$Q/../tiktok-studio}"; Z="$P/system"
rm -rf "$Z"; mkdir -p "$Z/projekte"
cp -r "$Q"/{bcc,config.yaml,requirements.txt,README.md,.env.example,.gitignore,sichern.sh} "$Z/"; mkdir -p "$Z/assets"; cp -r "$Q/assets/fonts" "$Z/assets/"; mkdir -p "$Z/assets/serie"; cp "$Q/assets/serie/figuren.json" "$Z/assets/serie/"
for d in "$Q"/projekte/*/; do n=$(basename "$d"); mkdir -p "$Z/projekte/$n/audio"; cp "$d"/*.json "$d"/*.md "$d"/bauplan.py "$Z/projekte/$n/" 2>/dev/null || true; cp "$d"/audio/{stimme.mp3,woerter_roh.json} "$Z/projekte/$n/audio/" 2>/dev/null || true; done
find "$Z" -name __pycache__ -prune -exec rm -r {} +
rm -f "$P/../tiktok-studio.plugin"; (cd "$P" && zip -qr ../tiktok-studio.plugin . -x '.git/*'); ls -la "$P/../tiktok-studio.plugin"

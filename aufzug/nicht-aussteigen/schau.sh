# schau.sh <zeiten> [spalten] [breite] : Vorschaubogen nach nicht-aussteigen/bogen.png
cd "$(dirname "$(readlink -f "$0")")/.."; export SZENE=/nicht-aussteigen/szene.js; D=nicht-aussteigen; rm -rf $D/probe; IFS=, read -ra T <<< "$1"; n=${#T[@]}; for k in 0 1 2 3; do l=""; for ((i=k;i<n;i+=4)); do l="$l,${T[i]}"; done; [ -n "$l" ] && node render.js $D/probe bilder:${l:1} & done; wait
ffmpeg -v error -y -pattern_type glob -i "$D/probe/*.jpg" -vf scale=${3:-315}:-2,tile=${2:-8}x$(((n+${2:-8}-1)/${2:-8})) -frames:v 1 $D/bogen.png

# schau.sh <zeiten> [spalten] : Vorschau in zwei Prozessen, Bogen nach bogen.png
cd "$(dirname "$(readlink -f "$0")")"; rm -rf probe; IFS=, read -ra T <<< "$1"; n=${#T[@]}; h=$(((n+1)/2)); a=$(IFS=,; echo "${T[*]:0:h}"); b=$(IFS=,; echo "${T[*]:h}")
node render.js probe bilder:$a & [ -n "$b" ] && node render.js probe bilder:$b & wait
ffmpeg -v error -y -pattern_type glob -i 'probe/*.jpg' -vf scale=${3:-420}:-2,tile=${2:-6}x$(((n+${2:-6}-1)/${2:-6})) -frames:v 1 bogen.png

cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; $P bau_szene.py; (cd ..; node mach-nicht-auf/bewegung.js > /dev/null); $P ton.py; $P grafik.py
seq 0 23 | xargs -P4 -I{} sh -c 'cd .. && SZENE=/mach-nicht-auf/szene.js node render.js mach-nicht-auf/bilder teil:{}/24'; bash fertig.sh; ffmpeg -v error -i mach-nicht-auf.mp4 -f null - && echo lesbar
$P sichtung.py 0 21 3 s1.png 14 & $P sichtung.py 21 42 3 s2.png 14 & $P sichtung.py 42 63 3 s3.png 14 & $P sichtung.py 63 82 3 s4.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(2475)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,2472) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(2445)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.6 2.0 3.8 10.4 11.6 13.0 14.6 18.2 19.6 21.0 22.0 24.0 26.9 29.3 30.6 35.0 37.4 38.6 41.8 43.5 45.6 48.2 54.4 56.0 58.7 61.2 62.4 73.3 76.0 77.4 80.9; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i mach-nicht-auf.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=16x2 -frames:v 1 ut.png; rm -r u
cp mach-nicht-auf.mp4 /home/user/ausgabe/

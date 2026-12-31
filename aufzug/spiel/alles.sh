cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; $P bau_szene.py; (cd ..; node spiel/bewegung.js > /dev/null); $P ton.py; $P grafik.py
seq 0 23 | xargs -P4 -I{} sh -c 'cd .. && SZENE=/spiel/szene.js node render.js spiel/bilder teil:{}/24'; bash fertig.sh; ffmpeg -v error -i spiel.mp4 -f null - && echo lesbar
$P sichtung.py 0 22 3 s1.png 14 & $P sichtung.py 22 44 3 s2.png 14 & $P sichtung.py 44 66 3 s3.png 14 & $P sichtung.py 66 86 3 s4.png 14 & $P sichtung.py 86 91.3 3 s5.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(2742)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,len(d)-1) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(len(s)-30)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.8 2.2 4 5.5 7.4 9.2 10.8 13 14.8 15.8 17.4 18.4 20.8 22.6 24.6 25.6 27 28.1 29.4 31.4 33.2 34.6 36 37.6 39.1 40.3 42.4 45 47.2 49.2 50.8 52 53.2 55 58 60 62 63 64.4 66 67.4 71.6 74.8 77.6 79.4 81.4 82.8 84.6 86.4 89; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i spiel.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=17x3 -frames:v 1 ut.png; rm -r u
cp spiel.mp4 /home/user/ausgabe/

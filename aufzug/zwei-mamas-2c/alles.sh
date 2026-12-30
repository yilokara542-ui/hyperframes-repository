cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; rm -rf bilder; $P bau_szene.py; (cd ..; node zwei-mamas-2c/bewegung.js > /dev/null); $P ton.py
for k in 0 1 2 3; do (cd ..; SZENE=/zwei-mamas-2c/szene.js node render.js zwei-mamas-2c/bilder teil:$k/4) & done; wait; bash fertig.sh; ffmpeg -v error -i zwei-mamas-teil2-neu.mp4 -f null - && echo lesbar
$P sichtung.py 0 17 3 s1.png 14 & $P sichtung.py 17 34 3 s2.png 14 & $P sichtung.py 34 51 3 s3.png 14 & $P sichtung.py 51 67.5 3 s4.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(2028)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,2025) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(1998)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.1 0.9 1.4 2.0 5.8 7.05 10.5 14.4 17.6 18.8 34.4 35.9 38.6 47.2 49.8 51.2 54.0 61.0 63.0 66.5; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i zwei-mamas-teil2-neu.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=10x2 -frames:v 1 ut.png; rm -r u
cp zwei-mamas-teil2-neu.mp4 /home/user/ausgabe/

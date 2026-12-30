cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; $P bau_szene.py; (cd ..; node zwei-mamas-2d/bewegung.js > /dev/null); $P ton.py
for k in 0 1 2 3; do (cd ..; SZENE=/zwei-mamas-2d/szene.js node render.js zwei-mamas-2d/bilder teil:$k/4) & done; wait; bash fertig.sh; ffmpeg -v error -i zwei-mamas-teil2-final2.mp4 -f null - && echo lesbar
$P sichtung.py 0 21 3 s1.png 14 & $P sichtung.py 21 42 3 s2.png 14 & $P sichtung.py 42 63 3 s3.png 14 & $P sichtung.py 63 83 3 s4.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(2508)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,2505) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(2478)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.1 0.9 1.8 5.8 8.6 10.8 13.1 14.8 21.6 23.6 28.0 39.5 41.2 44.0 47.0 55.0 58.0 60.0 60.8 65.0 71.8 75.4 76.8 78.9 82.5; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i zwei-mamas-teil2-final2.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=13x2 -frames:v 1 ut.png; rm -r u
cp zwei-mamas-teil2-final2.mp4 /home/user/ausgabe/

cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; $P bau_szene.py; (cd ..; node zwei-mamas-2d/bewegung.js > /dev/null); $P ton.py
for k in 0 1 2 3; do (cd ..; SZENE=/zwei-mamas-2d/szene.js node render.js zwei-mamas-2d/bilder teil:$k/4) & done; wait; bash fertig.sh; ffmpeg -v error -i zwei-mamas-teil2-final3.mp4 -f null - && echo lesbar
$P sichtung.py 0 22 3 s1.png 14 & $P sichtung.py 22 45 3 s2.png 14 & $P sichtung.py 45 67 3 s3.png 14 & $P sichtung.py 67 88 3 s4.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(2676)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,2673) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(2646)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.1 0.9 1.8 5.8 9.4 10.6 11.6 12.4 13.8 16.0 18.3 20.0 28.8 33.2 44.7 46.4 49.2 60.2 63.2 65.2 66.0 70.2 77.0 80.6 84.1 87.7; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i zwei-mamas-teil2-final3.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=13x2 -frames:v 1 ut.png; rm -r u
cp zwei-mamas-teil2-final3.mp4 /home/user/ausgabe/

cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; rm -rf bilder; $P bau_szene.py; (cd ..; node zwei-mamas-2b/bewegung.js > /dev/null); $P ton.py
for k in 0 1 2 3; do (cd ..; SZENE=/zwei-mamas-2b/szene.js node render.js zwei-mamas-2b/bilder teil:$k/4) & done; wait; bash fertig.sh; ffmpeg -v error -i zwei-mamas-teil2-rausrennen.mp4 -f null - && echo lesbar
$P sichtung.py 0 16.5 3 s1.png 14 & $P sichtung.py 16.5 33 3 s2.png 14 & $P sichtung.py 33 49.5 3 s3.png 14 & $P sichtung.py 49.5 66 3 s4.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(1980)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,1977) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(1950)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.1 1.0 1.8 2.2 3.4 6.8 11.2 14.2 16.8 21.6 34 36 39.8 52 58.5 65; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i zwei-mamas-teil2-rausrennen.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=8x2 -frames:v 1 ut.png; rm -r u
cp zwei-mamas-teil2-rausrennen.mp4 /home/user/ausgabe/

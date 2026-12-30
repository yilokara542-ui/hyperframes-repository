cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; $P bau_szene.py; (cd ..; node beerdigung/bewegung.js > /dev/null); $P ton.py; $P grafik.py
seq 0 23 | xargs -P4 -I{} sh -c 'cd .. && SZENE=/beerdigung/szene.js node render.js beerdigung/bilder teil:{}/24'; bash fertig.sh; ffmpeg -v error -i meine-beerdigung.mp4 -f null - && echo lesbar
$P sichtung.py 0 22 3 s1.png 14 & $P sichtung.py 22 45 3 s2.png 14 & $P sichtung.py 45 67 3 s3.png 14 & $P sichtung.py 67 86 3 s4.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(2580)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,2577) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(2550)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.5 1.8 3.5 6.8 12.6 14.0 15.6 17.6 20.6 22.0 23.4 28.2 29.6 32.6 37.0 39.8 42.4 45.6 52.0 53.0 58.2 65.0 66.6 69.2 77.8 78.8 80.9 84.0; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i meine-beerdigung.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=14x2 -frames:v 1 ut.png; rm -r u
cp meine-beerdigung.mp4 /home/user/ausgabe/

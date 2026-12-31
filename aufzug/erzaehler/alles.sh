cd "$(dirname "$(readlink -f "$0")")"; P=$PWD/../../viral-story-engine/backend/.venv/bin/python; $P bau_szene.py; (cd ..; node erzaehler/bewegung.js > /dev/null); $P ton.py; $P grafik.py
seq 0 23 | xargs -P4 -I{} sh -c 'cd .. && SZENE=/erzaehler/szene.js node render.js erzaehler/bilder teil:{}/24'; bash fertig.sh; ffmpeg -v error -i erzaehler.mp4 -f null - && echo lesbar
$P sichtung.py 0 22 3 s1.png 14 & $P sichtung.py 22 44 3 s2.png 14 & $P sichtung.py 44 66 3 s3.png 14 & $P sichtung.py 66 86 3 s4.png 14 & wait
$P - <<'Q'
import cv2,numpy as np
L=[cv2.resize(cv2.imread(f'bilder/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_4),(135,240)).astype(np.float32) for i in range(2592)]
l=np.array([x.mean() for x in L]);d=np.array([np.abs(a-b).mean() for a,b in zip(L,L[1:])])
print('Spruenge',[(round((i+1)/30,2),round(float(d[i]),1),round(float(max(d[i-1],d[i+1])),1)) for i in range(1,2589) if d[i]>2 and d[i]>2*max(d[i-1],d[i+1])]);s=np.abs(np.diff(l))>12;print('Helligkeitswechsel/s max',max(s[i:i+30].sum() for i in range(2562)),'Kontrast Bild 1',cv2.imread('bilder/00000.jpg',0).std().round())
Q
mkdir -p u; i=0; for t in 0.8 2.6 4.2 5.8 7.4 9.0 10.1 11.6 13.2 14.3 16.0 18.4 22.2 23.7 24.8 26.3 29.0 33.4 34.4 38.0 39.2 40.2 41.0 42.2 44.4 46.2 48.6 49.9 51.0 52.1 53.6 55.2 58.8 61.0 63.6 64.4 66.0 67.6 71.2 73.4 75.4 77.0 82.4 83.6 85.2; do printf -v n %02d $i; ffmpeg -v error -y -ss $t -i erzaehler.mp4 -frames:v 1 -vf scale=300:-2 u/$n.png </dev/null; i=$((i+1)); done; ffmpeg -v error -y -i u/%02d.png -vf tile=15x3 -frames:v 1 ut.png; rm -r u
cp erzaehler.mp4 /home/user/ausgabe/

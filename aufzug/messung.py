# Sprechdichte, Pausen, Lautheitsverlauf, Schnitte und Kamerabewegung je Video
import sys,subprocess,numpy as np,cv2,wave
for i in sys.argv[1:]:
    f=f'vid/{i}.mp4'; w=wave.open(f'vid/{i}.wav');a=np.frombuffer(w.readframes(w.getnframes()),'<i2')/32768;sr=16000
    h=sr//20;r=np.array([np.sqrt(np.mean(a[k:k+h]**2)) for k in range(0,len(a)-h,h)]);db=20*np.log10(r+1e-6)
    c=cv2.VideoCapture(f);fps=c.get(5);p=None;m=[];cut=[];n=0
    while True:
        ok,b=c.read()
        if not ok:break
        if n%3==0:
            g=cv2.resize(cv2.cvtColor(b,6),(72,128)).astype(np.float32)
            if p is not None:
                d=np.abs(g-p).mean();m.append(d)
                if d>38:cut.append(round(n/fps,1))
            p=g
        n+=1
    m=np.array(m);print(i,'%.0fs'%(n/fps),'fps%.0f'%fps,'laut>-25dB %.0f%%'%(100*(db>-25).mean()),'dB Quantile',np.percentile(db,[10,50,90]).round(),'Bewegung med %.1f p90 %.1f still<0.7 %.0f%%'%(np.median(m),np.percentile(m,90),100*(m<.7).mean()),'harte Wechsel',cut[:14])

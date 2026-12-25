"""Removes meaningless generated glyphs from the book cover in gen/story/n7.mp4 (tracked by hand-measured keyframes)."""
import cv2,numpy as np,os,subprocess
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gen','story'); s,o=R+'/n7.mp4',R+'/n7_raw.mp4'
if not os.path.exists(o): os.rename(s,o)
K=np.array([[2.2,240,656],[2.5,239,658],[3,237,660],[4,235,664],[5,234,675],[6,229,680],[7,225,688],[7.6,222,696],[10,212,722]],float)
v=cv2.VideoCapture(o); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','480x854','-r','30','-i','-','-c:v','libx264','-crf','6','-pix_fmt','yuv420p',s],stdin=subprocess.PIPE); i=0
while 1:
    ok,f=v.read()
    if not ok: break
    t=i/30; i+=1
    if t>=2.2:
        x,y=np.interp(t,K[:,0],K[:,1]),np.interp(t,K[:,0],K[:,2]); box=np.zeros(f.shape[:2],np.uint8); cv2.fillPoly(box,[cv2.boxPoints(((x,y),(51+t*.3,11.5+t*.15),-13)).astype(np.int32)],255)
        g=f[...,1].astype(int); med=np.median(g[(box>0)&(g<112)]) if ((box>0)&(g<112)).any() else 80
        m=((box>0)&(g>med+9)).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((3,3),np.uint8))&box; f=cv2.inpaint(f,m,3,cv2.INPAINT_TELEA)
    p.stdin.write(f.tobytes())
p.stdin.close(); p.wait()

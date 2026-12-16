from PIL import Image, ImageOps
import subprocess, os, sys
import numpy as np
if len(sys.argv)<4:
    sys.exit(f'usage: python3 {sys.argv[0]} photo1.jpg photo2.jpg [photo3.jpg ...] out.mp4')
paths=sys.argv[1:-1]; out=sys.argv[-1]
if os.path.abspath(out) in [os.path.abspath(p) for p in paths]:
    sys.exit('error: output path must differ from the input photos')
W,H=720,1280; R=15/720; FPS=30; SEG=90; N=len(paths)
def cover(p):
    im=ImageOps.exif_transpose(Image.open(p)).convert('RGB'); s=max(W/im.width,H/im.height)
    im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    x=(im.width-W)//2; y=(im.height-H)//2; return im.crop((x,y,x+W,y+H))
imgs=[cover(p) for p in paths]
def lum(im):
    a=np.asarray(im.resize((16,16)),dtype=float)
    return (0.299*a[:,:,0]+0.587*a[:,:,1]+0.114*a[:,:,2]).mean()
imgs=sorted(imgs,key=lum,reverse=True)
means=[np.asarray(im.resize((1,1)),dtype=float)[0,0] for im in imgs]
spots=[]
for i in range(N):
    # next photo hidden in current photo i
    outer=np.asarray(imgs[i].resize((90,160)),dtype=float)
    pw,ph=9,16; best=None
    for y in range(0,160-ph,2):
        for x in range(0,90-pw,2):
            m=outer[y:y+ph,x:x+pw].reshape(-1,3).mean(axis=0)
            d=((m-means[(i+1)%N])**2).sum()
            if best is None or d<best[0]: best=(d,(x+pw/2)/90,(y+ph/2)/160)
    sx,sy=best[1],best[2]
    spots.append((min(max(sx,R/2+0.02),1-R/2-0.02),min(max(sy,R/2+0.02),1-R/2-0.02)))
print('spots',[(round(a,2),round(b,2)) for a,b in spots])
shifted=[]
for i in range(N):
    sx,sy=spots[i]
    outer=np.asarray(imgs[i],dtype=float)
    x0,y0=int((sx-R/2)*W),int((sy-R/2)*H)
    patch_mean=outer[y0:y0+int(R*H),x0:x0+int(R*W)].reshape(-1,3).mean(axis=0)
    arr=np.asarray(imgs[(i+1)%N],dtype=float)
    delta=(patch_mean-arr.reshape(-1,3).mean(axis=0))*0.7
    shifted.append(Image.fromarray(np.clip(arr+delta,0,255).astype(np.uint8)))
proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-maxrate','7000k','-bufsize','14000k','-movflags','+faststart','-video_track_timescale','15360',out],stdin=subprocess.PIPE)
for f in range(SEG*N):
    i=f//SEG; u=(f%SEG)/SEG
    s=R**u; k=(1-s)/(1-R)
    sx,sy=spots[i]
    cx=0.5+(sx-0.5)*k; cy=0.5+(sy-0.5)*k
    outer=imgs[i].transform((W,H),Image.AFFINE,(s,0,cx*W-W/2*s,0,s,cy*H-H/2*s),resample=Image.BICUBIC)
    a=s/R
    src=Image.blend(shifted[i],imgs[(i+1)%N],u)
    inner=src.convert('RGBA').transform((W,H),Image.AFFINE,(a,0,(cx-sx+R/2-s/2)/R*W,0,a,(cy-sy+R/2-s/2)/R*H),resample=Image.BICUBIC,fillcolor=(0,0,0,0))
    frame=outer.convert('RGBA'); frame.alpha_composite(inner)
    proc.stdin.write(frame.convert('RGB').tobytes())
proc.stdin.close()
if proc.wait()!=0:
    sys.exit('error: ffmpeg failed, no video written')
print('done',out)

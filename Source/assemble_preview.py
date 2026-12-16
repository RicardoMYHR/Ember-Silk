from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe, count_frames_and_secs
import subprocess,sys
lab=Path(__file__).resolve().parents[3]/'Saved/SilkLab'
root=Path(__file__).resolve().parents[1]/'Preview'
ffmpeg=get_ffmpeg_exe()
def run(*args):
 subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y',*args],check=True,cwd=lab)
intro=[
 ('01','赤潮','SILK PEEL','FF5247'),
 ('05','归烬','REASSEMBLY','FF5247'),
 ('02','霜裂','FROST SHEAR','87E5FF'),
 ('03','烬旋','SOLAR TWIST','FFB450'),
 ('04','星爆','NOVA BLOOM','D79AFF'),
 ('07','箭头控制','LIVE PLANE','FF7669'),
 ('06','骨骼动画','SKINNED MESH','FF7669')]
clip=[]
def text(s,color,size,x,y,font='msyh'):
 return "drawtext=fontfile='C\\:/Windows/Fonts/"+font+".ttc':text='"+s+"':fontcolor="+color+":fontsize="+str(size)+":x="+str(x)+":y="+str(y)+":text_shaping=1"
for num,title,en,color in intro:
 frames=lab/('Take'+num+'.mp4')
 count=count_frames_and_secs(str(frames))[0]
 assert count==(80 if num=='06' else 152),(num,count)
 filters=['drawbox=x=41:y=40:w=3:h=49:color=0x'+color+':t=fill',
 text(num+'   '+title,'white',24,58,37,'msyhbd'),text(en,'0x'+color,13,59,73,'msyhbd')]
 fn='Part'+num+'.mp4'
 clip.append("file '"+fn+"'")
 run('-i',str(frames),'-vf',','.join(filters),'-c:v','libx264','-pix_fmt','yuv420p','-crf','15','-preset','medium','-threads','5','-an',fn)
 if 'test' in sys.argv:
    run('-ss','0.96','-i',fn,'-frames:v','1','caption.png')
    break
else:
 (lab/'parts.txt').write_text('\n'.join(clip))
 run('-f','concat','-safe','0','-i','parts.txt','-c','copy','-bsf:v','filter_units=remove_types=6','-movflags','+faststart',str(root/'EmberVeil_Silk.mp4'))
 run('-i',str(root/'EmberVeil_Silk.mp4'),'-vf','scale=512:320,select=eq(n\\,48)+eq(n\\,242)+eq(n\\,362)+eq(n\\,504)+eq(n\\,672)+eq(n\\,810)+eq(n\\,942)+eq(n\\,960),tile=2x4','-frames:v','1',str(root/'Overview.png'))




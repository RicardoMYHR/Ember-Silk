"""Assemble the two 48 fps takes without time interpolation."""
import pathlib, subprocess,sys
from imageio_ffmpeg import get_ffmpeg_exe, count_frames_and_secs
root=pathlib.Path(__file__).resolve().parents[1]
lab=root.parents[1]/'Saved/SilkLab'
ff=get_ffmpeg_exe()
def run(*args):
    subprocess.run([ff,'-loglevel','error','-y',*args],check=True,cwd=lab)
def text(label,color,size,x,y,font='msyhbd',enable=''):
    output="drawtext=fontfile='C\\:/Windows/Fonts/"+font+".ttc':text='"+label+"':fontcolor=0x"+color+":fontsize="+str(size)+":x="+str(x)+":y="+str(y)+":text_shaping=1"
    return output+(":enable='"+enable+"'" if enable else '')
def line(x,y,w,h,color):
    return 'drawbox=x=%d:y=%d:w=%d:h=%d:color=0x%s:t=fill'%(x,y,w,h,color)
def composition(test=False):
    fs=['hstack=inputs=2:shortest=1','pad=1600:900:0:0:color=0x151417',
        line(798,0,4,791,'151417'),line(799,811,2,70,'373338')]
    for x,a,num,label,sub in [(0,'C4BFC2','01','原版','整片同时松开'),(800,'FF6356','02','柔性版','从片梢逐点揭起')]:
        fs.extend([line(x+42,824,4,46,a),text(num,a,23,x+63,830),
               text(label,'FAF8F6',29,x+116,826),text(sub,'BEB9BD',21,x+245,833,'msyh')])
    if test:fs.append(text("局部慢放    0.25×","FF796C",23,"1548-tw",831))
    else:
        fs.append(text("原速    1×","E6DFDB",23,"1548-tw",831,enable="lt(n,152)"))
        fs.append(text("局部慢放    0.25×","FF796C",23,"1548-tw",831,enable="gte(n,152)"))
    return ','.join(fs)
if 'test' in sys.argv:
    run('-i','V1/0228.png','-i','V2/0228.png','-filter_complex',composition(True),'-frames:v','1','A-B.png')
else:
    for name in ('V1','V2'):
        assert count_frames_and_secs(str(lab/(name+'.mp4')))[0]==360
    dest=root/'Preview'/'Peel_Compare.mp4'
    run('-i','V1.mp4','-i','V2.mp4','-filter_complex',composition(),'-c:v','libx264','-preset','medium','-pix_fmt','yuv420p','-crf','14','-threads','6','-an','-bsf:v','filter_units=remove_types=6','-movflags','+faststart',str(dest))
    run('-ss','4.77','-i',str(dest),'-frames:v','1',str(dest.with_suffix('.png')))
    print(dest,count_frames_and_secs(str(dest)))


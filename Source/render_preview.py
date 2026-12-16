import sys,pathlib,bpy as b
src=pathlib.Path(__file__).resolve().parent
root=src.parent
sys.path.insert(0,str(src))
from studio import *
from encode import FrameStream
assert b.app.background and not b.data.filepath
b.ops.wm.open_mainfile(filepath=str(root/'EmberVeil_Silk.blend'),load_ui=False)
args=sys.argv[sys.argv.index('--')+1:]
for s in sorted(b.data.scenes,key=lambda s:s.name):
    number=s.name[:2]
    if len(args)>1 and number not in args[1:]:continue
    b.context.window.scene=s
    gpu(s)
    s.render.use_persistent_data=True
    s.cycles.max_bounces=2
    s.cycles.use_denoising=True
    s.cycles.denoiser='OPTIX'
    s.cycles.denoising_use_gpu=True
    s.cycles.use_adaptive_sampling=False
    if 'still' in args:
        render(s,root/'Preview'/(number+'.png'),s.frame_current,1440,900,28)
    elif 'check' in args:
        render(s,root/'Preview'/(number+'.png'),s.frame_current,832,520,5)
    elif 'anim' in args:
        lab=root.parents[1]/'Saved'/'SilkLab'
        s.render.resolution_x=1152;s.render.resolution_y=720;s.cycles.samples=8
        s.render.image_settings.compression=14
        with FrameStream(lab,'Take'+number,48) as stream:
            for i in range(2*(s.frame_end-s.frame_start+1)):
                stream.frame(s,i,s.frame_start+.5*i)


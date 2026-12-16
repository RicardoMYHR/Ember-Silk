"""Two synchronous takes. Fresh background instance only, never saves either file."""
import sys, pathlib, bpy as b
assert b.app.background and not b.data.filepath
root=pathlib.Path(__file__).resolve().parents[1]
lab=root.parents[1]/'Saved/SilkLab'
sys.path.insert(0,str(root/'Source'))
from studio import camera_view, gpu
from encode import FrameStream
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for name in ('V1','V2'):
    if args and name not in args:continue
    path=(lab/'Before.blend' if (lab/'Before.blend').is_file() else root.parent/'EmberVeil/EmberVeil.blend') if name=='V1' else root/'EmberVeil_Silk.blend'
    b.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    s=next(s for s in b.data.scenes if s.name.startswith('01'))
    b.context.window.scene=s
    d=lab/name;d.mkdir(exist_ok=True,parents=True)
    gpu(s)
    s.render.use_persistent_data=True;s.cycles.max_bounces=2
    s.cycles.use_denoising=True;s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
    s.cycles.use_adaptive_sampling=False
    s.render.resolution_x=800;s.render.resolution_y=792;s.cycles.samples=10
    s.render.image_settings.compression=15
    # First, 76 actual timeline frames at 2 samples per frame. Then 26 frames
    # from the peeling interval, with eight real evaluations per frame.
    with FrameStream(lab,name) as stream:
        for i in range(360):
            if i<152:
                f=1+i*.5
                camera_view(s.camera,(.26,0,.68),9.62,.57,.117)
            else:
                p=(i-152)/208
                f=10+(i-152)/8
                camera_view(s.camera,(.46-.71*p,-.46,.75-.76*p),5.01+.77*p,.57,.16)
            stream.frame(s,i,f)

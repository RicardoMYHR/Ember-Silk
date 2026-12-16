"""Stream Blender frames into a local intermediate instead of filling a drive with PNGs."""
import sys, os, pathlib, subprocess, shutil
class FrameStream:
    def __init__(self,folder,name,rate=48):
        self.dir=pathlib.Path(folder)
        self.dir.mkdir(exist_ok=True,parents=True)
        self.sink=self.dir/(name+'.mp4')
        self.scratch=self.dir/(name+'_current.png')
        self.rate=rate
    def __enter__(self):
        ff=os.environ.get('ES_ENCODER') or shutil.which('ffmpeg')
        if not ff:
            raise RuntimeError('Set ES_ENCODER to the local FFmpeg executable or place FFmpeg in PATH.')
        self.encoder=subprocess.Popen([ff,'-v','error','-y','-f','image2pipe','-framerate',str(self.rate),
                        '-vcodec','png','-i','pipe:0','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv444p',
                        '-threads','4','-an','-movflags','+faststart',str(self.sink)],stdin=subprocess.PIPE,
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        return self
    def frame(self,s,i,f):
        import bpy
        s.frame_set(int(f),subframe=f%1)
        s.render.filepath=str(self.scratch)
        bpy.ops.render.render(write_still=True,scene=s.name)
        self.encoder.stdin.write(self.scratch.read_bytes())
        if i%12==0:print('STREAM',self.sink.stem,i,round(f,3),flush=True)
    def __exit__(self,kind,value,trace):
        try:self.encoder.stdin.close()
        finally:status=self.encoder.wait()
        if not kind and status:raise RuntimeError('FFmpeg failed: '+str(status))


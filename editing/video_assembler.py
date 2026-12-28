import argparse,os,subprocess
p=argparse.ArgumentParser(); p.add_argument('--input',required=True); p.add_argument('--output',required=True); p.add_argument('--fps',type=int,default=24); a=p.parse_args(); os.makedirs(os.path.dirname(os.path.abspath(a.output)),exist_ok=True)
subprocess.run(['ffmpeg','-y','-framerate',str(a.fps),'-i',os.path.join(a.input,'frame_%04d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-movflags','+faststart',a.output],check=True)

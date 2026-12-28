import argparse,glob,os,subprocess
p=argparse.ArgumentParser(); p.add_argument('target'); a=p.parse_args()
if os.path.isdir(a.target):
 fs=sorted(glob.glob(os.path.join(a.target,'*.png'))); print('PNG frames:',len(fs)); assert fs and all(os.path.getsize(f)>0 for f in fs),'Missing or empty frames'; print('PASS')
elif os.path.isfile(a.target):
 assert os.path.getsize(a.target)>0,'Empty file'
 try: subprocess.run(['ffprobe','-v','error','-show_entries','format=duration,size','-of','default=nw=1',a.target],check=True)
 except FileNotFoundError: print('ffprobe unavailable; file exists and is non-empty')
else: raise SystemExit('Target not found')

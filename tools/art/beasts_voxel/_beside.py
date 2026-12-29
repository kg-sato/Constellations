"""Old beside new, for trying another shape on creatures:
    python tools/art/beasts_voxel/_beside.py <name> <Id>[:<parts>] ...      parts = which stay smooth (a pattern, default all, "-" = as OWN in _step.py has it)
Builds them (the model in assets/models/BeastsVoxel is the new one then) -> qa/beasts/voxel/beside_<name><n>.jpg; what was there before stays in qa/beasts/voxel/old"""
import sys,subprocess,shutil,os,concurrent.futures as cf
from PIL import Image,ImageDraw,ImageFont
name,jobs=sys.argv[1],[a.split(':',1) if ':' in a else [a,'.'] for a in sys.argv[2:]]
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..'))
O='qa/beasts/voxel/old/'; os.makedirs(O,exist_ok=True)
def go(j):
    i,s=j
    if not os.path.exists(O+i+'.jpg'):
        shutil.copy(f'qa/beasts/voxel/{i}.jpg',O)
        for e in ('glb','json'): shutil.copy(f'assets/models/BeastsVoxel/{i}.{e}',O)
    a=[] if s=='-' else ['smooth='+s,'wide=1']
    r=subprocess.run([sys.executable,'tools/art/turn.py','tools/art/beasts_voxel/_step.py',i,'colour',*a],capture_output=True,text=True,errors='replace')
    t=r.stdout+r.stderr; open(f'qa/beasts/voxel/log/{i}.txt','w',encoding='utf-8').write(t)
    if 'Traceback' in t: print(i,t[t.index('Traceback'):][-500:])
with cf.ThreadPoolExecutor(6) as p: list(p.map(go,jobs))
f=ImageFont.truetype('arialbd.ttf',20); w,h=480,432
for q in range(0,len(jobs),8):
    L=jobs[q:q+8]; o=Image.new('RGB',(4*w,h*-(-len(L)//2))); d=ImageDraw.Draw(o)
    for k,(i,s) in enumerate(L):
        x,y=k%2*2*w,k//2*h
        for c,p in enumerate((O+i+'.jpg',f'qa/beasts/voxel/{i}.jpg')):
            im=Image.open(p).convert('RGB'); a,b=im.width//2,im.height//2
            o.paste(im.crop((0,0,a,b)).resize((w,h),Image.LANCZOS),(x+c*w,y)); o.paste(im.crop((a,b,2*a,2*b)).resize((w*2//5,h*2//5),Image.LANCZOS),(x+c*w+w-w*2//5,y+h-h*2//5))
        d.text((x+4,y+4),i,font=f,fill='yellow',stroke_width=2,stroke_fill='black')
    o.save(f'qa/beasts/voxel/beside_{name}{q//8+1}.jpg',quality=86)
print('done',len(jobs))

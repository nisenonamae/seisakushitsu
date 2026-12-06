"""lab/jissen-1：実験用の描き出し。制作室の tools/vis/parts3.html_scene を、そのまま（書き換えずに）借りる。
読む HTML の場所だけ、このフォルダの写し（html/）に向ける。元の tools/vis/html は読まない・書かない。
使い方： python3 render.py still <mode> <t1,t2,...> <out.png>   ／   python3 render.py mp4 <mode> <秒> <out.mp4> [scale]"""
import sys,os,json,asyncio,base64,io
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.abspath(os.path.join(HERE,'../..'))
sys.path.insert(0,os.path.join(REPO,'tools')); sys.path.insert(0,os.path.join(REPO,'tools','vis'))
def still(mode,ts,out,extra=None):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={'width':1280,'height':720})
        logs=[]; pg.on('console',lambda m:logs.append(m.text)); pg.on('pageerror',lambda e:logs.append('ERR '+str(e)))
        pg.goto('file://'+os.path.join(HERE,'html','arabia.html'))
        par={'mode':mode}; par.update(extra or {})
        pg.evaluate(f"window.setup&&setup({json.dumps(par)},10)"); pg.wait_for_function('window.READY!==false',timeout=20000)
        ims=[]
        for t in ts:
            u=pg.evaluate(f"(render({t}),document.getElementById('c').toDataURL('image/png'))")
            ims.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'))
        b.close()
    n=len(ims); cols=1 if n==1 else (2 if n<=4 else 3); rows=(n+cols-1)//cols; w=1280 if n==1 else 640; h=w*9//16
    sh=Image.new('RGB',(cols*w,rows*h),'black')
    for i,im in enumerate(ims): sh.paste(im.resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
    sh.save(out); print('書いた',out,'エラー',[l for l in logs if 'ERR' in l][:3])
def mp4(mode,dur,out,scale=1,extra=None):
    import vis.parts3 as P3
    P3.HERE=HERE          # ← 借りた関数が読む HTML の場所を、この実験の写しに向ける（メモリの上だけ。ファイルは変えない）
    if scale>1: P3.SCALE=scale
    spec={'t':'html','page':'arabia','mode':mode}; spec.update(extra or {})
    P3.html_scene(spec,dur,out,''); print('書いた',out)
if __name__=='__main__':
    a=sys.argv
    if a[1]=='still': still(a[2],[float(x) for x in a[3].split(',')],a[4])
    else: mp4(a[2],float(a[3]),a[4],float(a[5]) if len(a)>5 else 1)

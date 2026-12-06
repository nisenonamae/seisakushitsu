"""棚おろし：動画の場面ごとに 1 コマ（場面のまん中の時刻）を抜き出して、36 コマずつの一覧にする。
読むだけ：データのリポジトリ（notion-daily/roadmap/apps/seisakushitsu）の data.json・videos/<id>/draft_v*.json・.mp4。何も書きこまない。
使い方： python3 make_sheets.py <データのフォルダ> <出す先のフォルダ>
一覧の画像には、動画で使った写真（他の人の写真）が写るので、公開のリポジトリには入れていない（.gitignore）。この道具で作り直せる。"""
import json,subprocess,os,sys
from PIL import Image,ImageDraw
data,out=sys.argv[1],sys.argv[2]
V={'sentaku':('pmwg08esspq5j','draft_v5'),'jinko':('pmwj8x4ghaety','draft_v13'),'la':('pmwj8x6yoe0tw','draft_v7')}
d=json.load(open(data+'/data.json'));P={x['id']:x for x in d['projects']};rows=[]
os.makedirs(out+'/sheets',exist_ok=True)
for key,(pid,ver) in V.items():
    base=f'{data}/videos/{pid}/{ver}';j=json.load(open(base+'.json'));bl={b['id']:b for b in P[pid]['flesh']['blocks']};cnt={};tmp=f'/tmp/tana/{key}';os.makedirs(tmp,exist_ok=True)
    for i,s in enumerate(j['shots']):
        b=bl.get(s['block'],{});k=cnt.get(s['block'],0);cnt[s['block']]=k+1;bs=b.get('shots') or [];sp=bs[k] if k<len(bs) else {}
        fn=f'{tmp}/{i:03d}.jpg'
        subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f"{(s['start']+s['end'])/2:.2f}",'-i',base+'.mp4','-frames:v','1','-vf','scale=320:180','-q:v','4',fn])
        rows.append(dict(video=key,i=i,tag=s['tag'],role=s['role'],start=s['start'],end=s['end'],t=s['t'],page=sp.get('page'),mode=sp.get('mode'),screen=(b.get('screen') or '')[:80],frame=os.path.exists(fn)))
    n=len(j['shots'])
    for a in range(0,n,36):
        im=Image.new('RGB',(1920,1080),'black');dr=ImageDraw.Draw(im)
        for q in range(a,min(n,a+36)):
            fn=f'{tmp}/{q:03d}.jpg';x,y=(q-a)%6*320,(q-a)//6*180
            if os.path.exists(fn):im.paste(Image.open(fn),(x,y))
            dr.rectangle([x,y,x+46,y+16],fill='black');dr.text((x+3,y+2),str(q),fill='yellow')
        im.save(f'{out}/sheets/{key}_{a//36}.jpg',quality=80)
json.dump(rows,open(out+'/shots_raw.json','w'),ensure_ascii=False,indent=0)

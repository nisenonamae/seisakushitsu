import sys,json,math,numpy as np,cv2
sys.path.insert(0,'/home/claude/seisakushitsu/tools/kahitsu');import render_parts as RP
def P(id,name,z,color,pts,parent=None,joint=False): return dict(id=id,name=name,z=z,color=color,pts=[[float(v) for v in p[:2]]+([1] if len(p)>2 else []) for p in pts],joint=joint,parent=parent,strokes=[])
def circ(cx,cy,rx,ry,n=8,rot=0):
    a=math.radians(rot);return [(cx+rx*math.cos(t)*math.cos(a)-ry*math.sin(t)*math.sin(a),cy+rx*math.cos(t)*math.sin(a)+ry*math.sin(t)*math.cos(a)) for t in [2*math.pi*i/n for i in range(n)]]
def bar(x0,y0,x1,y1,w):
    d=np.array([x1-x0,y1-y0],float);d/=np.linalg.norm(d);n=np.array([-d[1],d[0]])*w/2
    return [(x0-n[0],y0-n[1],1),(x1-n[0],y1-n[1],1),(x1+n[0],y1+n[1],1),(x0+n[0],y0+n[1],1)]
WH='#ebebed';SH='#c6c6ca'
wingW=[(255,262),(330,248),(400,268),(428,318),(406,366),(352,386),(318,375,1),(282,386),(246,375,1),(214,379),(192,360),(206,330),(262,292)]
parts=[
 P('legF','脚（奥）',1,'#a53538',[(346,484,1),(361,484,1),(359,548),(363,560),(359,572),(371,708),(432,728,1),(432,736,1),(338,736,1),(352,708),(343,572),(337,560),(343,548)],'body'),
 P('legN','脚（手前）',1.5,'#cf4144',[(304,484,1),(320,484,1),(318,548),(322,560),(318,572),(332,708),(384,728,1),(384,736,1),(283,736,1),(284,728),(312,708),(302,572),(296,560),(302,548)],'body'),
 P('tailsh','尾羽の下の影',2,SH,[(84,498),(160,462),(300,464),(248,482),(140,506),(96,510)],'body'),
 P('body','胴',3,WH,[(245,270),(330,238),(425,234),(500,292),(500,372),(456,422),(398,452),(352,486),(300,482),(230,462),(190,400),(200,320)]),
 P('belly','腹の影',3.3,SH,[(352,442,1),(394,438),(374,478),(350,485)],'body'),
 P('spear','槍の柄（首のうしろ側）',4,'#8f6a3f',bar(187,36,446,227,19),'neck'),
 P('spear2','槍の柄（首の前側）',7.5,'#8f6a3f',bar(462,239,600,341,19),'spear'),
 P('tipL','穂先（明るい面）',4.05,'#9c9c9f',[(640,360,1),(668,352),(745,442,1)],'spear'),
 P('tip','槍の穂先',4.1,'#6a6a6d',[(634,364,1),(654,362),(745,442,1),(650,402),(640,386,1)],'spear'),
 P('bind','巻いた腱',4.2,'#a8946a',bar(586,326,640,366,23),'spear'),
 P('wingB','翼（黒い風切り羽）',5,'#1d1d1f',[(252,268),(170,330),(95,410),(50,470,1),(60,505),(150,466),(260,440),(350,410),(410,372),(428,320),(330,300)],'body'),
 P('wingsh','翼の下の影',5.5,SH,[(x+8,y+13)+((1,) if len(q)>2 else ()) for q in wingW for x,y in [q[:2]]][3:11],'wingW'),
 P('wingW','翼（白い羽）',6,WH,wingW,'body'),
 P('hlw0','翼の光 1',6.5,'#ffffff',circ(323,265,31,12,6,-8),'wingW'),
 P('hlw1','翼の光 2',6.5,'#ffffff',circ(378,288,20,15,6),'wingW'),
 P('neck','首',7,WH,[(404,100),(468,126),(492,185),(510,250),(505,305),(455,318),(412,280),(408,240),(432,206),(424,158)],'body',True),
 P('necksh','あごの下の影',7.4,SH,[(438,112,1),(456,124),(486,124,1),(470,142),(450,136)],'neck'),
 P('billsh','くちばしの影',7.7,'#a53236',[(492,118,1),(630,205,1),(498,132)],'bill'),
 P('bill','くちばし',7.6,'#cc3c40',[(488,104,1),(514,94),(630,205,1),(494,131)],'head',True),
 P('head','頭',8,WH,circ(455,86,56,45,8,-8),'neck',True),
 P('eyering','目のふち',9,'#c0393b',[(455,76,1),(474,70),(495,97,1),(470,95)],'head'),
 P('eye','目',10,'#141414',circ(474,83,8,8,6),'head'),
 P('hlh','頭の光',9,'#ffffff',circ(443,57,16,9,6,-6),'head'),
]
item=dict(id='kounotori_yari',name='コウノトリ（槍が刺さったまま立つ）',kind='動かす素材',w=780,h=780,bg='#e9e6dc',parts=parts)
pack=dict(v=3,pack='wataridori_parts_001',title='渡り鳥 序・コウノトリ（絵の AI の絵を手本に、図形から起こした）',items=[item])
json.dump(pack,open('wataridori_parts_001.json','w'),ensure_ascii=False,indent=1)
print(len(parts),sum(len(p['pts']) for p in parts),max(len(p['pts']) for p in parts))
ren=np.array(RP.render(item,parts))[...,::-1]
im=cv2.imread('stork_fixed.png');orig=cv2.resize(im[100:1400,700:2000],(780,780),interpolation=cv2.INTER_AREA)
cv2.imwrite('parts_cmp.png',np.hstack([orig,ren]))

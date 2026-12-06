// lab/jissen-1（2026-12-06）：実践テスト用の場面。元のファイル（arabia.html・arabia_intro.js・arabia_intro7.js・lib.js）の写しの上に、この 1 ファイルだけを足す。
// J0：素材の確認（hp3 の全身を、向きを変えて陸に並べる）
SC.j0=function(t){rect(0,0,W,H,'#ead9b0');rect(0,300,W,60,'#d9b77a');rect(0,640,W,80,'#d9b77a');
 [0,45,90,135,180].forEach((a,i)=>hp3({x:140+i*250,y:230,s:.42,yaw:a,seed:2},t,{full:1}));
 [0,20,340,0,0].forEach((a,i)=>hp3({x:170+i*250,y:560,s:.5,yaw:a,seed:2},t,{full:1,hyaw:[0,0,0,.6,-.6][i],jaw:i===2?.0:0}))};

// ── 修正（1 つ）：陸に立つ全身のカバに、足もとの影を足す ──
//   元の hp3 は、全身（o.full）で描くと、影を描かずに終わる（水の中の「映り込み」は、全身でない時だけ）。陸に置くと、体が浮いて見える。
//   hp3 そのものは書き換えず、外から包む：足もとに影を描いてから、hp3 を呼ぶ。息づかい（体が上下にごく小さく伸び縮み）も、ここで足す。
const J_FOOT=116;   // hp3 の全身で、原点から足の裏までの高さ（s=1 の時）。j0 の絵で確かめた値
function hpLand(h,t,o={}){const th=(h.yaw||0)*Math.PI/180,cT=Math.cos(th),sT=Math.sin(th),s=h.s,fy=h.y+J_FOOT*s,hy=o.hyaw||0;
 if(!o.noShadow){const rx=Math.hypot(285*cT,100*sT)*s*(1-.1*Math.abs(hy)),cx=h.x+18*cT*s;
  g.save();blurOn(10*s);g.globalAlpha=.30;ell(cx,fy+4*s,rx,rx*.11+7*s,'#6b4423');blurOff();
  g.globalAlpha=.34;blurOn(4*s);ell(cx-60*cT*s,fy+2*s,rx*.62,rx*.05+5*s,'#5a3819');blurOff();g.restore()}
 const br=1+.006*Math.sin(t*1.9)*(o.breath==null?1:o.breath);
 g.save();g.translate(h.x,fy);g.scale(1,br);g.translate(-h.x,-fy);hp3(h,t,{...o,full:1});g.restore()}
// 修正の前後を並べる（左＝元のまま hp3 を呼ぶ／右＝hpLand）
SC.j0b=function(t){sandBase();sandP();hp3({x:330,y:440,s:.62,yaw:12,seed:2},t,{full:1});hpLand({x:950,y:440,s:.62,yaw:12,seed:2},t,{})};

// ── 動き（1 つ）：絵コンテ 0-2「あれ、水がない」の主役：砂の上に残されたカバが、こちらを向いて、まばたきする ──
//   使うのは hp3 の今ある指定だけ：hyaw（首を回す）・tilt（頭の傾き）・v.bt（まばたきの時刻）・v.ft（耳をふる時刻）
const J1={x:640,y:404,s:.92,yaw:12,seed:2};
SC.j1=function(t){sandBase();sandP();
 const h={...J1};h.v=hv(h.seed);h.v.bt=[2.15,2.6,4.35].map(x=>x+h.seed*.37);h.v.ft=[.55,3.3].map(x=>x-h.seed);   // まばたき 2 回（きょとん）＋1 回／耳 2 回
 const k=ease(tw(t,1.0,.75)),back=ease(tw(t,3.9,.9))*.12;
 const hyaw=.74*k-back+.018*Math.sin(t*1.3)*k, tilt=-.02+.07*pulse(t,1.0,.9)-.045*k+.01*Math.sin(t*.9);
 hpLand(h,t,{hyaw,tilt});
 reeds(-1,C.fgS,.35);reeds(1,C.fgS,.3)};

// lab/jissen-2（2026-12-06）：ChatGPT が描いた部品シートを切り分けた画像（../parts/pXX.png）を、関節でつないで動かす「切り絵」のカバ。
// 座標は、もとのシートの画素のまま（胴の左上＝(128,57)）。置き場所と関節の位置は、Claude が目で決めた値。
const KP={earN:[0,1213,17],earF:[1,1362,17],body:[2,128,57],head:[3,1106,143],eyeC:[4,1559,146],tail:[5,34,247],jaw:[6,1158,410],legA:[7,1162,567],legB:[8,492,577],legC:[9,135,580],legD:[10,855,590]};
const KI={};let KSKIN='#8a6470';window.READY=false;
(function(){let n=0;const ks=Object.keys(KP);for(const k of ks){const im=new Image();im.onload=()=>{KI[k]=im;if(++n===ks.length){try{const c=document.createElement('canvas');c.width=KI.head.width;c.height=KI.head.height;const x=c.getContext('2d');x.drawImage(KI.head,0,0);const d=x.getImageData(236,74,1,1).data;KSKIN=`rgb(${d[0]},${d[1]},${d[2]})`}catch(e){}window.READY=true}};im.src='../parts/p'+String(KP[k][0]).padStart(2,'0')+'.png'}})();
// 部品を置く：dx,dy＝シートの位置からのずれ／pv＝回す中心（組み上げたあとの座標）／a＝角度／dark＝暗くする（奥の脚）
function kpart(k,dx,dy,pv,a,dark){const [_,x,y]=KP[k],im=KI[k];g.save();if(pv){g.translate(pv[0],pv[1]);g.rotate(a||0);g.translate(-pv[0],-pv[1])}
 if(dark){g.filter=`brightness(${dark})`}g.drawImage(im,x+dx,y+dy);g.restore()}
const K_FOOT=786,K_CX=640;   // 足の裏の高さ・体のまん中（組み上げたあとの座標）
// o：head（首の角度）・jaw（口の開き 0〜1）・blink（0/1）・earN/earF（耳の角度）・tail（しっぽの角度）・legs[4]（脚の角度：手前後ろ・手前前・奥後ろ・奥前）・breath
function kaba(x,y,s,t,o={}){const lg=o.legs||[0,0,0,0],hd=o.head||0,jw=(o.jaw||0)*.3,br=1+.006*Math.sin(t*1.9);
 g.save();g.translate(x,y);g.scale(s,s);g.translate(-K_CX,-K_FOOT);
 if(!o.noShadow){g.save();g.globalAlpha=.3;blurOn(12);ell(690,K_FOOT+4,620,58,'#6b4423');blurOff();g.globalAlpha=.3;blurOn(5);ell(640,K_FOOT+2,470,26,'#5a3819');blurOff();g.restore()}
 g.translate(0,K_FOOT);g.scale(1,br);g.translate(0,-K_FOOT);
 kpart('legA',-728,-134,[556,470],lg[2],.78);kpart('legD',122,-158,[1090,470],lg[3],.9);                      // 奥の脚（後ろ・前）
 kpart('tail',62,-6,[150,246],o.tail||0);
 kpart('body',0,0);
 kpart('legC',64,-130,[330,480],lg[0]);kpart('legB',354,-142,[972,470],lg[1]);                                 // 手前の脚（後ろ・前）
 const N=[1052,300];g.save();g.translate(N[0],N[1]);g.rotate(hd);g.translate(-N[0],-N[1]);                    // ここから頭（首を中心に回る）
 kpart('earF',-78,54,[1327,186],o.earF||0,.82);
 kpart('jaw',-104,-92,[1100,372],jw);
 kpart('head',-96,0);
 kpart('earN',-6,62,[1250,194],o.earN||0);
 if(o.blink){ell(1274,215,17,15,KSKIN);const im=KI.eyeC;g.drawImage(im,1274-im.width/2,215-im.height/2+3)}
 g.restore();g.restore()}
// 置き方の確かめ：左＝組み上げ、右＝口を開ける・首を上げる・脚を振る
SC.k0=function(t){rect(0,0,W,H,'#ead9b0');rect(0,560,W,160,'#d9b77a');kaba(340,600,.36,t,{});kaba(960,600,.36,t,{head:-.14,jaw:1,blink:1,earN:-.3,tail:.4,legs:[.2,-.2,-.2,.2]})};
// 動き：砂の上で、気づいて顔を上げる → まばたき 2 回 → 耳 → 口を少し開ける → 戻る（横向きの切り絵なので、「こちらを向く」は作れない）
function kMove(t){const k=ease(tw(t,1.0,.75)),back=ease(tw(t,3.9,.9));
 const fl=(t0)=>{const u=(t-t0)/.75;return u>0&&u<1?Math.sin(u*34)*(1-u)*.35:0};
 const bl=[2.2,2.68,4.42].some(b=>t>b&&t<b+.11)?1:0;
 return{head:-.15*k+.06*back+.012*Math.sin(t*1.3),jaw:.5*pulse(t,3.0,.9),blink:bl,earN:fl(.55)+fl(3.3),earF:fl(.6)*.8+fl(3.35)*.8,tail:.18*Math.sin(t*2.1)+.5*pulse(t,1.2,.5)}}
SC.k1=function(t){sandBase();sandP();kaba(640,512,.4,t,kMove(t));reeds(-1,C.fgS,.35);reeds(1,C.fgS,.3)};
// 並べる：左＝今日の hp3（jissen-1 の j1 と同じ動き）、右＝切り絵
SC.k2=function(t){sandBase();sandP();
 const h={x:300,y:430,s:.6,yaw:12,seed:2};h.v=hv(h.seed);h.v.bt=[2.15,2.6,4.35].map(x=>x+h.seed*.37);h.v.ft=[.55,3.3].map(x=>x-h.seed);
 const k=ease(tw(t,1.0,.75)),back=ease(tw(t,3.9,.9))*.12;hpLand(h,t,{hyaw:.74*k-back+.018*Math.sin(t*1.3)*k,tilt:-.02+.07*pulse(t,1.0,.9)-.045*k+.01*Math.sin(t*.9)});
 kaba(930,500,.3,t,kMove(t))};

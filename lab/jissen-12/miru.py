# 確かめる画面（kakunin.html）を作る。作り手・12月22日「動画を見て気になった所をチャットに書く形だと、チャットと動画を何回も往復する。もっと快適なサイクルにしたい」
#   → 1つの画面で：通しの動画を選ぶ → 見ながら下の欄に打ちはじめると動画が止まり、その時の場面の番号と秒が付く → Enter で残して続きが流れる → 最後に「ぜんぶコピー」してチャットに貼る
#   動画は大きいので画面には入れない（端末の中のファイルを選ぶだけ。どこにも送らない）。メモは端末の中に残る
# 使い方：python3 miru.py <場面の表.json> <出力.html>   （tooshi.py が通しを作るたびに呼ぶ）
import json, sys, time
HTML = r'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>確かめる画面</title><style>
:root{--bg:#17131c;--card:#231d2b;--line:#3a3145;--tx:#f3eef7;--sub:#a99fb5;--ac:#ffb454;--ac2:#7fd1b9}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--tx);font:17px/1.6 "Hiragino Sans","Noto Sans JP",system-ui,sans-serif}
#wrap{max-width:980px;margin:0 auto;padding:10px 12px 60px}
#top{position:sticky;top:0;z-index:5;background:var(--bg);padding-bottom:8px}
video{width:100%;max-height:52vh;background:#000;border-radius:10px;display:block}
#pick{display:block;border:2px dashed var(--line);border-radius:14px;padding:38px 16px;text-align:center;font-size:20px;cursor:pointer}
#pick b{color:var(--ac)}#pick small{display:block;color:var(--sub);font-size:14px;margin-top:6px}
#bar{display:flex;gap:8px;align-items:center;margin-top:8px}
#now{flex:none;background:var(--ac);color:#231505;font-weight:800;border-radius:9px;padding:6px 12px;font-size:19px;min-width:118px;text-align:center}
#memo{flex:1;min-width:0;background:var(--card);border:2px solid var(--line);border-radius:9px;color:var(--tx);font:inherit;font-size:18px;padding:8px 12px}
#memo:focus{outline:none;border-color:var(--ac)}
button{font:inherit;border:0;border-radius:9px;padding:8px 14px;cursor:pointer;background:var(--card);color:var(--tx);border:1px solid var(--line)}
#save{background:var(--ac2);color:#0c2a22;font-weight:800;border:0}
#nav{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}#nav button{padding:5px 12px;font-size:15px}#name{color:var(--sub);font-size:14px;margin-left:auto;align-self:center}
h2{font-size:15px;color:var(--sub);margin:18px 0 6px;font-weight:600;display:flex;align-items:center;gap:10px}h2 span{flex:1}
#copy{background:var(--ac);color:#231505;font-weight:800;border:0}
.row{display:flex;gap:10px;align-items:flex-start;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin-bottom:6px}
.row .t{flex:none;color:var(--ac);font-weight:800;cursor:pointer;min-width:104px}.row .x{flex:none;color:var(--sub);background:none;border:0;padding:0 4px;font-size:20px}
.row .m{flex:1;min-width:0;white-space:pre-wrap;word-break:break-word;outline:none}.row .m:focus{background:#2d2637;border-radius:6px}
#empty{color:var(--sub);padding:10px 2px}#toast{position:fixed;left:50%;bottom:22px;transform:translateX(-50%);background:var(--ac2);color:#0c2a22;font-weight:800;padding:9px 18px;border-radius:99px;opacity:0;transition:opacity .2s;pointer-events:none}
.hide{display:none!important}
</style></head><body><div id="wrap">
<label id="pick"><b>通しの動画をえらぶ</b><small>jo_tooshi_bangou.mp4（どこにも送りません）</small><input id="file" type="file" accept="video/*" hidden></label>
<div id="top" class="hide"><video id="v" controls playsinline></video>
<div id="bar"><div id="now">–</div><input id="memo" placeholder="気になったら、ここに打つ（動画が止まる）→ Enter" autocomplete="off"><button id="save">残す</button></div>
<div id="nav"><button data-s="-5">← 5秒</button><button data-s="5">5秒 →</button><button id="prev">前の場面</button><button id="next">次の場面</button><span id="name"></span></div></div>
<div id="list" class="hide"><h2><span>メモ <b id="cnt">0</b></span><button id="clear">ぜんぶ消す</button><button id="copy">ぜんぶコピー</button></h2><div id="rows"></div><div id="empty">まだありません</div></div>
</div><div id="toast"></div>
<script>
const SCENES=__SCENES__, VER="__VER__", KEY="kakunin_memo_v1";
const $=id=>document.getElementById(id), v=$("v"), memo=$("memo");
let notes=[], held=null;
try{notes=JSON.parse(localStorage.getItem(KEY)||"[]")}catch(e){}
function keep(){try{localStorage.setItem(KEY,JSON.stringify(notes))}catch(e){}}
function sceneAt(t){for(const s of SCENES){if(t>=s[2]&&t<s[3])return s}return SCENES[SCENES.length-1]}
function tag(t){const s=sceneAt(t);return s[0]+"  "+Math.max(0,Math.floor(t-s[2]))+"秒"}
function toast(x){const e=$("toast");e.textContent=x;e.style.opacity=1;clearTimeout(toast.h);toast.h=setTimeout(()=>e.style.opacity=0,1400)}
function row(n){const r=document.createElement("div");r.className="row";
  const t=document.createElement("div");t.className="t";t.textContent=tag(n.t);t.onclick=()=>{v.currentTime=Math.max(0,n.t-1.5);v.play().catch(()=>{})};
  const m=document.createElement("div");m.className="m";m.contentEditable="true";m.textContent=n.m;m.oninput=()=>{n.m=m.textContent;keep()};
  const x=document.createElement("button");x.className="x";x.textContent="×";x.onclick=()=>{notes=notes.filter(o=>o!==n);keep();r.remove();count()};
  r.append(t,m,x);return r}
function count(){$("cnt").textContent=notes.length;$("empty").classList.toggle("hide",notes.length>0)}
function draw(){const b=$("rows");b.textContent="";notes.sort((a,c)=>a.t-c.t).forEach(n=>b.append(row(n)));count()}
function add(){const x=memo.value.trim();if(!x)return;const n={t:held==null?v.currentTime:held,m:x};notes.push(n);keep();
  const b=$("rows"),rs=[...b.children],i=notes.slice().sort((a,c)=>a.t-c.t).indexOf(n);b.insertBefore(row(n),rs[i]||null);count();   // 一覧は作り直さない（スクロールが動かないように）
  memo.value="";held=null;v.play().catch(()=>{})}
memo.addEventListener("input",()=>{if(held==null&&memo.value){held=v.currentTime;v.pause()} if(!memo.value)held=null});
memo.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.isComposing&&e.keyCode!==229){e.preventDefault();add()}});
$("save").onclick=add;
v.addEventListener("timeupdate",()=>{$("now").textContent=tag(held==null?v.currentTime:held)});
document.querySelectorAll("#nav [data-s]").forEach(b=>b.onclick=()=>{v.currentTime=Math.max(0,v.currentTime+ +b.dataset.s)});
$("prev").onclick=()=>{const i=SCENES.indexOf(sceneAt(v.currentTime));v.currentTime=(v.currentTime-SCENES[i][2]>2?SCENES[i]:SCENES[Math.max(0,i-1)])[2]+0.01};
$("next").onclick=()=>{const i=SCENES.indexOf(sceneAt(v.currentTime));v.currentTime=SCENES[Math.min(SCENES.length-1,i+1)][2]+0.01};
document.addEventListener("keydown",e=>{const a=document.activeElement;if(a===memo||(a&&a.isContentEditable))return;
  if(e.key===" "){e.preventDefault();v.paused?v.play().catch(()=>{}):v.pause()} if(e.key==="ArrowLeft")v.currentTime-=3; if(e.key==="ArrowRight")v.currentTime+=3});
function text(){return notes.slice().sort((a,c)=>a.t-c.t).map(n=>{const s=sceneAt(n.t);return s[0]+"（"+Math.max(0,Math.floor(n.t-s[2]))+"秒）"+n.m}).join("\n")}
$("copy").onclick=async()=>{if(!notes.length)return;const x=text();try{await navigator.clipboard.writeText(x)}catch(e){const a=document.createElement("textarea");a.value=x;document.body.append(a);a.select();document.execCommand("copy");a.remove()}toast("コピーしました。チャットに貼ってください")};
$("clear").onclick=()=>{if(!notes.length)return;if($("clear").dataset.ok){notes=[];keep();draw();delete $("clear").dataset.ok;$("clear").textContent="ぜんぶ消す"}else{$("clear").dataset.ok=1;$("clear").textContent="もう一度押すと消える";setTimeout(()=>{delete $("clear").dataset.ok;$("clear").textContent="ぜんぶ消す"},2500)}};
function open(f){if(!f)return;v.src=URL.createObjectURL(f);$("name").textContent=f.name+"・表 "+VER;$("pick").classList.add("hide");$("top").classList.remove("hide");$("list").classList.remove("hide");draw();
  v.addEventListener("loadedmetadata",()=>{const d=SCENES[SCENES.length-1][3];if(Math.abs(v.duration-d)>2)toast("動画と場面の表が合っていないかも（新しい kakunin.html を使ってください）")},{once:true})}
$("file").onchange=e=>open(e.target.files[0]);
document.addEventListener("dragover",e=>e.preventDefault());document.addEventListener("drop",e=>{e.preventDefault();open(e.dataTransfer.files[0])});
window.__t={add,text,notes:()=>notes,tag};
</script></body></html>'''
def make(src, out):
    sc = json.load(open(src)); open(out, 'w').write(HTML.replace('__SCENES__', json.dumps(sc, ensure_ascii=False)).replace('__VER__', time.strftime('%m/%d %H:%M', time.gmtime(time.time() + 9 * 3600)))); print(out, len(sc))
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] not in ('okuru', 'yomu'): make(sys.argv[1], sys.argv[2])


# ---- 確かめる画面を「開くだけ」にする（作り手・12月22日「いちいちダウンロードするのめんどくさい」）----
#   通しを小さめに作り直して notion-daily の videos/<題材>/kakunin/ に置く（tooshi.mp4・tooshi.json）。画面は制作室の kakunin.html（GitHub Pages。トークンは制作室と同じ）。
#   作り手のメモは同じ所の memo.json に自動で入る → 直しに入る前に yomu() で読む。使い方：python3 miru.py okuru ／ python3 miru.py yomu
import os, subprocess
KDIR = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/kakunin/'
def okuru(src='/home/claude/out/jo_tooshi_bangou'):
    os.makedirs(KDIR, exist_ok=True); subprocess.run(['git', '-C', KDIR, 'pull', '-q', '--rebase', '--autostash'], check=False)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', src + '.mp4', '-vf', 'scale=960:540', '-c:v', 'libx264', '-preset', 'slow', '-crf', '29', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '80k', '-movflags', '+faststart', '/tmp/okuru_tooshi.mp4'], check=True)   # リポジトリの外で作る（書いている途中に別の git の作業が重なって、途中で切れた動画を届けた・12月25日）
    assert float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', '/tmp/okuru_tooshi.mp4'])) > 60; import shutil; shutil.copy('/tmp/okuru_tooshi.mp4', KDIR + 'tooshi.mp4')
    ver = time.strftime('%m/%d %H:%M', time.gmtime(time.time() + 9 * 3600)); n = os.path.getsize(KDIR + 'tooshi.mp4'); assert n < 95e6, n
    import heikou, tooshi; nb = heikou.bangou(tooshi.SEG, tooshi.KUGIRI)
    json.dump({'ver': ver, 'bytes': n, 'by': heikou.watashi(), 'nushi': {k: heikou.nushi(v) for k, v in nb.items()}, 'stems': nb, 'sig': {k: (open(heikou.BD + v + '.moto').read() if os.path.exists(heikou.BD + v + '.moto') else '') for k, v in nb.items()}, 'scenes': json.load(open(src + '.json'))}, open(KDIR + 'tooshi.json', 'w'), ensure_ascii=False)   # sig＝場面ごとの中身の印（確かめる画面が、前に見た版とくらべて変わった場面を出す）
    for k in range(6):
        subprocess.run(['git', '-C', KDIR, 'add', 'tooshi.mp4', 'tooshi.json'], check=True); subprocess.run(['git', '-C', KDIR, 'commit', '-qm', '制作室: 確かめる画面の通し ' + ver], check=False)
        if subprocess.run(['git', '-C', KDIR, 'pull', '-q', '--rebase', '--autostash', '-X', 'theirs'], check=False).returncode: subprocess.run(['git', '-C', KDIR, 'rebase', '--abort'], check=False); time.sleep(5); continue   # ぶつかったら自分が今作った通しを採る
        json.load(open(KDIR + 'tooshi.json'))                                                             # 表が読めることを確かめてから上げる
        if subprocess.run(['git', '-C', KDIR, 'push', '-q'], check=False).returncode == 0: break
        time.sleep(6)
    print('okuru', ver, round(n / 1e6, 1), 'MB')
def yomu():
    subprocess.run(['git', '-C', KDIR, 'pull', '-q', '--rebase', '--autostash'], check=False); p = KDIR + 'memo.json'
    if not os.path.exists(p): print('メモはまだありません'); return
    d = json.load(open(p)); v = json.load(open(KDIR + 'tooshi.json'))['ver']; print('メモの版', d['ver'], '／今の通し', v, '／', d['updatedAt'])
    for n in d['notes']: print(n['tag'], n['m'])
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] in ('okuru', 'yomu'): globals()[sys.argv[1]]()

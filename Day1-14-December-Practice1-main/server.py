import sys, re, webbrowser, requests
from threading import Timer
from concurrent.futures import ThreadPoolExecutor
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

STEAM_IDS = [
    1091500, 1174180, 292030, 730, 271590, 1086940, 570, 1245620, 1593500,
    1817070, 1172470, 578080, 2358720, 1623730, 553850, 413150, 105600,
    252490, 359550, 12210, 1546970, 814380, 489830, 377160, 1145360
]

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}
CACHE = {}

def eval_gpu(gpu):
    g = gpu.lower()
    if any(x in g for x in ["5090","4090"]): return 98
    if any(x in g for x in ["5080","4080","7900 xtx"]): return 90
    if any(x in g for x in ["5070","4070","3080","3090","6800","6900","7800","7900"]): return 78
    if any(x in g for x in ["5060","4060","3060","3070","6700","7700","7600"]): return 62
    if any(x in g for x in ["2060","2070","2080","1660","1080","5700","6600"]): return 48
    if any(x in g for x in ["1060","1070","1650","1050 ti","580","590","5500"]): return 34
    if any(x in g for x in ["1050","960","970","750","570","vega","iris"]): return 22
    return 25

def eval_cpu(cpu):
    c = cpu.lower()
    if any(x in c for x in ["i9","ryzen 9","7800x3d","9800x3d"]): return 95
    if any(x in c for x in ["i7","ryzen 7","13600","14600"]): return 80
    if any(x in c for x in ["12400","13400","14400","5600","7500","7600"]): return 68
    if any(x in c for x in ["i5","ryzen 5"]): return 58
    if any(x in c for x in ["i3","ryzen 3"]): return 38
    return 45

def evaluate_hw(cpu, gpu, ram):
    s = int(eval_gpu(gpu) * 0.65 + eval_cpu(cpu) * 0.25)
    try:
        r_gb = int(ram)
        if r_gb >= 32: s += 10
        elif r_gb >= 16: s += 7
        elif r_gb >= 8: s += 3
    except ValueError: pass
    return max(5, min(s, 100))

def extract_part(html, keys):
    lines = re.split(r'<br\s*/?>|</li>|</p>', html, flags=re.I)
    for line in lines:
        clean = re.sub(r'<[^>]+>', '', line).strip()
        if any(k in clean.lower() for k in keys):
            res = re.sub(r'^[^:]+:\s*', '', clean)
            res = re.sub(r'Требуются 64-разрядные.*|Requires a 64-bit.*', '', res, flags=re.I).strip()
            if res:
                return res[:36] + ("..." if len(res) > 36 else "")
    return "Стандартная модель"

def parse_req(html):
    t = re.sub(r'<[^>]+>', ' ', html).lower()
    if any(x in t for x in ["4080","4070","3080","6800","7800"]): return 68
    if any(x in t for x in ["3070","3060","2080","2070","6700","6600"]): return 50
    if any(x in t for x in ["2060","1080","1070","1660","5700"]): return 38
    if any(x in t for x in ["1060","1050","970","960","580","570"]): return 24
    if any(x in t for x in ["750","660","gt ","intel hd","2 gb"]): return 14
    return 22

def get_raw_game(aid, cc="US"):
    key = f"{aid}_{cc}"
    if key in CACHE: return CACHE[key]
    try:
        domain = "https://store." + "steampowered.com"
        lang = "russian" if cc.upper() in ["RU", "KZ", "UA", "BY"] else "english"
        u = f"{domain}/api/appdetails?appids={aid}&cc={cc}&l={lang}"
        resp = requests.get(u, headers=HEADERS, timeout=7)
        if resp.status_code != 200: return None
        r = resp.json()
        if not r or not r.get(str(aid), {}).get("success"): return None
        CACHE[key] = r[str(aid)]["data"]
        return CACHE[key]
    except Exception: return None
def fetch_one(aid, user_score, ram_gb, cc="US", force_show=False):
    d = get_raw_game(aid, cc)
    if not d: return None
    if d.get("type") != "game" and not force_show: return None
    req = d.get("pc_requirements", {})
    m_html = req.get("minimum", "") if isinstance(req, dict) else ""
    r_html = req.get("recommended", "") if isinstance(req, dict) else ""
    m_sc = parse_req(m_html)
    r_sc = max(m_sc + 14, parse_req(r_html))
    u_sc = r_sc + 16

    if user_score >= m_sc or force_show:
        genres_list = [x["description"] for x in d.get("genres", [])[:3]] or ["Action"]
        if user_score >= u_sc and ram_gb >= 12:
            preset_code, fps_num, fps_txt, pr, bg = "ultra", 90, "90–140+ FPS", "Ультра", "ultra"
        elif user_score >= r_sc:
            preset_code, fps_num, fps_txt, pr, bg = "high", 60, "60+ FPS", "Высокие", "high"
        elif user_score >= m_sc:
            preset_code, fps_num, fps_txt, pr, bg = "low", 30, "30–45 FPS", "Низкие/Средние", "low"
        else:
            preset_code, fps_num, fps_txt, pr, bg = "unplayable", 15, "< 25 FPS", "Не потянет", "bad"
        return {
            "id": aid, "title": d.get("name"), "img": d.get("header_image"),
            "genre": ", ".join(genres_list), "genres_raw": "|".join(genres_list).lower(),
            "fps_num": fps_num, "fps": fps_txt, "preset": pr,
            "preset_code": preset_code, "bg": bg
        }
    return None

def get_games(user_score, ram_gb, cc="US"):
    with ThreadPoolExecutor(max_workers=4) as ex:
        res = ex.map(lambda aid: fetch_one(aid, user_score, ram_gb, cc), STEAM_IDS)
    games = [g for g in res if g is not None]
    all_genres = sorted(list({g_name for g in games for g_name in g["genre"].split(", ")}))
    return games, all_genres

@app.route('/api/search')
def search_steam():
    q = request.args.get('q', '').strip()
    sc = int(request.args.get('score', 30))
    ram = int(request.args.get('ram', 16))
    cc = request.args.get('cc', 'US').upper()
    if not q: return jsonify([])
    try:
        domain = "https://store." + "steampowered.com"
        s_url = f"{domain}/api/storesearch/?term={q}&l=english&cc={cc}"
        items = requests.get(s_url, headers=HEADERS, timeout=6).json().get("items", [])[:10]
        ids = [it["id"] for it in items]
        with ThreadPoolExecutor(max_workers=4) as ex:
            res = ex.map(lambda aid: fetch_one(aid, sc, ram, cc, force_show=True), ids)
        return jsonify([g for g in res if g is not None])
    except Exception: return jsonify([])

@app.route('/game/<int:aid>')
def game_detail(aid):
    cpu = request.args.get('cpu', 'Unknown CPU')
    gpu = request.args.get('gpu', 'Unknown GPU')
    ram = request.args.get('ram', '16')
    cc = request.args.get('cc', 'US').upper()
    d = get_raw_game(aid, cc)
    if not d: return "Игра не найдена", 404

    req = d.get("pc_requirements", {})
    m_html = req.get("minimum", "") if isinstance(req, dict) else ""
    r_html = req.get("recommended", "") if isinstance(req, dict) else ""

    min_gpu_name = extract_part(m_html, ["graphics", "video", "видеокарта"])
    rec_gpu_name = extract_part(r_html, ["graphics", "video", "видеокарта"])
    min_cpu_name = extract_part(m_html, ["processor", "cpu", "процессор"])
    rec_cpu_name = extract_part(r_html, ["processor", "cpu", "процессор"])

    min_req_sc = parse_req(m_html)
    rec_req_sc = max(min_req_sc + 14, parse_req(r_html))

    u_gpu_sc = eval_gpu(gpu)
    u_cpu_sc = eval_cpu(cpu)

    gpu_ratio = round(max(0.4, u_gpu_sc / max(15, rec_req_sc)), 1)
    cpu_ratio = round(max(0.5, u_cpu_sc / max(15, rec_req_sc)), 1)

    gpu_pct = min(98, max(15, int((u_gpu_sc / (rec_req_sc * 1.35)) * 75)))
    cpu_pct = min(98, max(15, int((u_cpu_sc / (rec_req_sc * 1.35)) * 75)))
    min_mark = max(12, min(42, int((min_req_sc / (rec_req_sc * 1.35)) * 75)))
    rec_mark = max(min_mark + 26, min(85, int((rec_req_sc / (rec_req_sc * 1.35)) * 75)))

    if gpu_pct >= rec_mark:
        gpu_verdict = f"{gpu} в {gpu_ratio} раза быстрее рекомендованной. Игра пойдет на высоких/ультра настройках."
    elif gpu_pct >= min_mark:
        gpu_verdict = f"{gpu} соответствует минимальным требованиям. Игра запустится на низких/средних настройках."
    else:
        gpu_verdict = f"{gpu} слабее минимальных требований. Возможны низкий FPS и фризы."

    if cpu_pct >= rec_mark:
        cpu_verdict = f"{cpu} в {cpu_ratio} раза быстрее рекомендованного процессора. Упоров в процессор не будет."
    else:
        cpu_verdict = f"{cpu} справляется с базовой нагрузкой игры."

    steam_url = "https://store." + "https://steampowered.com" + f"{aid}/?cc={cc}"
    return render_template_string(DETAIL_HTML, game=d, cpu=cpu, gpu=gpu, ram=ram, cc=cc,
        min_gpu=min_gpu_name, rec_gpu=rec_gpu_name, min_cpu=min_cpu_name, rec_cpu=rec_cpu_name,
        gpu_pct=gpu_pct, cpu_pct=cpu_pct, min_mark=min_mark, rec_mark=rec_mark,
        gpu_verdict=gpu_verdict, cpu_verdict=cpu_verdict, steam_url=steam_url)
DETAIL_HTML = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><title>{{game.name}}</title>
<style>
body{font-family:'Segoe UI',sans-serif;background-color:#0b0d12;color:#fff;margin:0;padding:25px;min-height:100vh;position:relative;overflow-x:hidden}
#gameBg{position:fixed;inset:0;z-index:-2;background-size:cover;background-position:center top;filter:blur(2px) brightness(0.65);transform:scale(1.02)}
#vignette{position:fixed;inset:0;z-index:-1;background:radial-gradient(circle at center,rgba(10,12,18,0.35) 0%,rgba(10,12,18,0.88) 100%);pointer-events:none}
.wrap{max-width:960px;margin:0 auto}
.card{background:rgba(16,18,24,0.82);backdrop-filter:blur(14px);border-radius:18px;padding:30px;border:1px solid rgba(255,255,255,0.16);box-shadow:0 24px 60px rgba(0,0,0,0.85)}
.head{display:flex;gap:24px;align-items:center;flex-wrap:wrap;margin-bottom:28px;padding-bottom:22px;border-bottom:1px solid rgba(255,255,255,0.12)}
.head img{width:280px;border-radius:12px;box-shadow:0 8px 24px rgba(0,0,0,0.6)}
.sec{background:rgba(255,255,255,0.05);padding:24px;border-radius:14px;margin-bottom:24px;border:1px solid rgba(255,255,255,0.1)}
.st{font-size:22px;font-weight:bold;margin:0 0 8px}.ss{font-size:14px;color:#b8beca;margin-bottom:18px}
.rl{position:relative;height:78px;font-size:14px;color:#d0d5dd}
.rt-top{position:absolute;top:0;transform:translateX(-50%);white-space:nowrap;border-left:2px solid #4fc3f7;padding-left:8px;text-align:left}
.rt-bot{position:absolute;top:38px;transform:translateX(-50%);white-space:nowrap;border-left:2px solid #00e676;padding-left:8px;text-align:left}
.rt-top b{color:#4fc3f7;display:block;font-size:15px}
.rt-bot b{color:#00e676;display:block;font-size:15px}
.bw{position:relative;height:44px;background:#e4e7ec;border-radius:8px;overflow:hidden;display:flex;align-items:center}
.bf{height:100%;background:linear-gradient(90deg,#00b034,#00e640)}
.bn{position:absolute;right:16px;color:#111;font-weight:800;font-size:16px;background:rgba(255,255,255,0.85);padding:2px 8px;border-radius:4px}
.tk{position:absolute;top:0;bottom:0;width:1px;background:rgba(0,0,0,0.25)}
.pr{display:flex;justify-content:space-between;margin-top:12px;font-size:13px;text-align:center;color:#b0b5c0}
.pr b{color:#00e640;display:block;font-size:15px;margin-bottom:2px}
.vd{margin-top:18px;font-size:16px;line-height:1.55;background:rgba(0,0,0,0.45);padding:14px 18px;border-radius:10px;border-left:4px solid #00e640}
.ac{display:flex;justify-content:space-between;margin-top:26px;flex-wrap:wrap;gap:14px}
.btn{padding:13px 24px;border-radius:9px;text-decoration:none;font-weight:bold;font-size:15px;transition:0.2s}
.bb{background:rgba(255,255,255,0.14);color:#fff}.bb:hover{background:rgba(255,255,255,0.25)}
.bs{background:#00c853;color:#000}.bs:hover{background:#00e676}
</style></head><body>
{% set bg_img = game.screenshots[0].path_full if game.screenshots else (game.background_raw or game.background or game.header_image) %}
<div id="gameBg" style="background-image:url('{{bg_img}}')"></div>
<div id="vignette"></div>

<div class="wrap"><div class="card">
<div class="head"><img src="{{game.header_image}}" alt="{{game.name}}">
<div><h1 style="margin:0 0 10px;font-size:28px">{{game.name}}</h1>
<div style="color:#d0d5dd;font-size:15px">Ваша сборка: <b>{{gpu}}</b> | <b>{{cpu}}</b> | <b>{{ram}} ГБ ОЗУ</b></div></div></div>
<div class="sec"><div class="st">Ваша видеокарта в {{game.name}}</div>
<div class="ss">Уровни производительности ниже полосы соответствуют целевому значению FPS для каждой предустановки.</div>
<div class="rl"><div class="rt-top" style="left:{{min_mark}}%">минимальная<b>{{min_gpu}}</b></div>
<div class="rt-bot" style="left:{{rec_mark}}%">рекомендованная<b>{{rec_gpu}}</b></div></div>
<div class="bw"><div class="bf" style="width:{{gpu_pct}}%"></div>
<div class="tk" style="left:20%"></div><div class="tk" style="left:38%"></div><div class="tk" style="left:55%"></div><div class="tk" style="left:72%"></div><div class="tk" style="left:88%"></div>
<div class="bn">{{gpu}}</div></div>
<div class="pr"><div><b>30 @ low</b>1080p</div><div><b>60 @ med</b>1080p</div><div><b>60 @ high</b>1080p</div><div><b>60 @ ultra</b>1080p</div><div><b>60 @ QHD</b>1440p</div><div><b>60 @ epic</b>4K</div></div>
<div class="vd">{{gpu_verdict}}</div></div>
<div class="sec"><div class="st">Ваш процессор в {{game.name}}</div>
<div class="ss">Оценка вычислительной мощности процессора относительно системных требований игры.</div>
<div class="rl"><div class="rt-top" style="left:{{min_mark}}%">минимальный<b>{{min_cpu}}</b></div>
<div class="rt-bot" style="left:{{rec_mark}}%">рекомендованный<b>{{rec_cpu}}</b></div></div>
<div class="bw"><div class="bf" style="width:{{cpu_pct}}%"></div>
<div class="tk" style="left:25%"></div><div class="tk" style="left:50%"></div><div class="tk" style="left:75%"></div>
<div class="bn">{{cpu}}</div></div>
<div class="vd">{{cpu_verdict}}</div></div>
<div class="ac"><a href="javascript:history.back()" class="btn bb">← Назад к списку</a>
<a href="{{steam_url}}" target="_blank" rel="noopener" class="btn bs">Перейти на страницу в Steam ↗</a></div></div></div>
</body></html>"""


HTML = """<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8"><title>Project GameSaw</title>
<style>
body{font-family:'Segoe UI',sans-serif;background:#0f1115;color:#e4e6eb;margin:0;padding:20px}
.box{max-width:1100px;margin:0 auto}
.top,.bar{background:#181b22;padding:18px;border-radius:12px;margin-bottom:18px;border:1px solid #252a36}
.top{border-left:5px solid #00c853;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px}
.sc{background:#222733;padding:10px 18px;border-radius:8px;font-size:22px;font-weight:bold;color:#00e676;text-align:center}
.bar{display:flex;flex-direction:column;gap:14px}
.fr{display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:space-between}
.fg{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.lbl{font-size:12px;color:#8b92a5;text-transform:uppercase;margin-right:4px}
select,input{background:#252a36;color:#fff;border:1px solid #343b4c;padding:9px 12px;border-radius:7px;font-size:13px;outline:none}
.btn{background:#252a36;color:#fff;border:1px solid #343b4c;padding:9px 15px;border-radius:7px;cursor:pointer;font-weight:600;font-size:13px}
.bg{background:#00c853;color:#000;border-color:#00c853}
.br{background:rgba(255,82,82,0.15);color:#ff5252;border-color:#ff5252}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:18px}
a.card{background:#181b22;border-radius:10px;overflow:hidden;border:1px solid #252a36;display:flex;flex-direction:column;text-decoration:none;color:inherit;transition:0.2s}
a.card:hover{transform:translateY(-4px);border-color:#00c853}
.card img{width:100%;height:140px;object-fit:cover}
.cb{padding:14px;flex-grow:1;display:flex;flex-direction:column;justify-content:space-between}
.ct{font-size:16px;font-weight:bold;color:#fff;display:flex;justify-content:space-between}
.cg{font-size:13px;color:#8b92a5;margin:6px 0 12px}
.ft{display:flex;justify-content:space-between;align-items:center;border-top:1px solid #252a36;padding-top:10px}
.bd{padding:3px 9px;border-radius:5px;font-size:12px;font-weight:bold}
.ultra{color:#00e676;border:1px solid #00e676}.high{color:#29b6f6;border:1px solid #29b6f6}.low{color:#ffa726;border:1px solid #ffa726}.bad{color:#ff5252;border:1px solid #ff5252}
</style></head><body><div class="box">
<div class="top"><div><h2 style="margin:0 0 6px">Project GameSaw — Авто-анализ ПК</h2>
<div>CPU: <b>{{cpu}}</b> | GPU: <b>{{gpu}}</b> | RAM: <b>{{ram}} ГБ</b></div></div>
<div style="display:flex;gap:12px;align-items:center">
<div><div class="lbl" style="margin-bottom:4px">Регион:</div>
<input type="text" id="ccInp" value="{{cc}}" maxlength="2" style="width:45px;text-align:center;text-transform:uppercase;font-weight:bold" onchange="chgReg()">
<button class="btn" onclick="chgReg()">ОК</button></div>
<div class="sc">{{score}} / 100<div style="font-size:11px;color:#8b92a5;font-weight:normal">Индекс ПК</div></div></div></div>
<div class="bar"><div class="fr"><div class="fg">
<span class="lbl">Графика:</span>
<select id="pSel" onchange="flt()"><option value="all">Любая</option><option value="ultra">Ультра</option><option value="high">Высокие</option><option value="low">Низкие/Средние</option></select>
<span class="lbl" style="margin-left:8px">FPS:</span>
<select id="fSel" onchange="flt()"><option value="0">Любой</option><option value="90">90+ FPS</option><option value="60">60+ FPS</option><option value="30">30+ FPS</option></select>
<span class="lbl" style="margin-left:8px">Жанр:</span>
<select id="gSel" onchange="flt()"><option value="all">Все</option>{% for gn in genres %}<option value="{{gn|lower}}">{{gn}}</option>{% endfor %}</select></div>
<button class="btn br" onclick="rst()">✕ Сбросить</button></div>
<div class="fr"><div class="fg">
<input type="text" id="sInp" style="width:260px" placeholder="Поиск по списку или в Steam..." oninput="flt()" onkeydown="if(event.key==='Enter') srch()">
<button class="btn bg" id="sBtn" onclick="srch()">Найти в Steam</button></div>
<div style="font-size:14px;color:#a0a6b5">Игр: <b id="cnt" style="color:#fff">{{games|length}}</b></div></div></div>
<div class="grid" id="grid">{% for g in games %}
<a href="/game/{{g.id}}?cpu={{cpu|urlencode}}&gpu={{gpu|urlencode}}&ram={{ram}}&cc={{cc}}" class="card" data-id="{{g.id}}" data-preset="{{g.preset_code}}" data-fps="{{g.fps_num}}" data-g="{{g.genres_raw}}" data-t="{{g.title|lower}}">
<img src="{{g.img}}"><div class="cb">
<div><div class="ct"><span>{{g.title}}</span><span style="font-size:11px;color:#00e676">Тест ПК →</span></div>
<div class="cg">{{g.genre}}</div></div>
<div class="ft"><span class="bd {{g.bg}}">{{g.preset}}</span><b>{{g.fps}}</b></div>
</div></a>{% endfor %}</div></div>
""" + "<scr" + "ipt>" + """
const SC={{score}}, RM={{ram_int}}, CS="{{cpu|urlencode}}", GS="{{gpu|urlencode}}";
function chgReg(){const cc=document.getElementById('ccInp').value.trim().toUpperCase()||'US';const u=new URL(window.location.href);u.searchParams.set('cc',cc);window.location.href=u.toString();}
function flt(){
const p=document.getElementById('pSel').value, f=parseInt(document.getElementById('fSel').value), g=document.getElementById('gSel').value, q=document.getElementById('sInp').value.toLowerCase().trim();
let v=0;
document.querySelectorAll('.card').forEach(c=>{
const ok=(p==='all'||c.getAttribute('data-preset')===p)&&(f===0||parseInt(c.getAttribute('data-fps'))>=f)&&(g==='all'||c.getAttribute('data-g').includes(g))&&(!q||c.getAttribute('data-t').includes(q));
c.style.display=ok?'flex':'none'; if(ok)v++;
});
document.getElementById('cnt').innerText=v;
}
function rst(){document.getElementById('pSel').value='all';document.getElementById('fSel').value='0';document.getElementById('gSel').value='all';document.getElementById('sInp').value='';flt();}
async function srch(){
const q=document.getElementById('sInp').value.trim(), cc=document.getElementById('ccInp').value.trim().toUpperCase()||'US';
if(!q)return; const b=document.getElementById('sBtn'); b.innerText='Ищем...'; b.disabled=true;
try{
const resp=await fetch(`/api/search?q=${encodeURIComponent(q)}&score=${SC}&ram=${RM}&cc=${cc}`);
const list=await resp.json(), grid=document.getElementById('grid');
list.forEach(g=>{
if(document.querySelector(`.card[data-id="${g.id}"]`))return;
const a=document.createElement('a'); a.href=`/game/${g.id}?cpu=${CS}&gpu=${GS}&ram=${RM}&cc=${cc}`; a.className='card';
a.setAttribute('data-id',g.id); a.setAttribute('data-preset',g.preset_code); a.setAttribute('data-fps',g.fps_num); a.setAttribute('data-g',g.genres_raw); a.setAttribute('data-t',g.title.toLowerCase());
a.innerHTML=`<img src="${g.img}"><div class="cb"><div><div class="ct"><span>${g.title}</span><span style="font-size:11px;color:#00e676">Тест ПК →</span></div><div class="cg">${g.genre}</div></div><div class="ft"><span class="bd ${g.bg}">${g.preset}</span><b>${g.fps}</b></div></div>`;
grid.prepend(a);
});
flt();
}finally{b.innerText='Найти в Steam';b.disabled=false;}
}
""" + "</scr" + "ipt></body></html>"

@app.route('/')
def index():
    cpu = request.args.get('cpu', 'Не определен')
    gpu = request.args.get('gpu', 'Не определена')
    ram = request.args.get('ram', '16')
    cc = request.args.get('cc', 'US').upper()
    sc = evaluate_hw(cpu, gpu, ram)
    ram_int = int(ram) if ram.isdigit() else 16
    games, genres = get_games(sc, ram_int, cc)
    return render_template_string(HTML, cpu=cpu, gpu=gpu, ram=ram, ram_int=ram_int, cc=cc, score=sc, games=games, genres=genres)

def open_br(cpu, gpu, ram):
    host = "http://localhost" + ":5000"
    webbrowser.open_new(f"{host}/?cpu={cpu}&gpu={gpu}&ram={ram}&cc=US")

if __name__ == '__main__':
    c_arg = sys.argv[1] if len(sys.argv) > 1 else "Unknown CPU"
    g_arg = sys.argv[2] if len(sys.argv) > 2 else "Unknown GPU"
    r_arg = sys.argv[3] if len(sys.argv) > 3 else "16"
    Timer(1.2, open_br, args=[c_arg, g_arg, r_arg]).start()
    app.run(port=5000)

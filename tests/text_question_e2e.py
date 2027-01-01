"""文字題測試：python -X utf8 tests/text_question_e2e.py [截圖資料夾] [網址]。不會寫進任何試算表（擋掉 script.google.com）。"""
import functools, http.server, json, pathlib, sys, threading
from playwright.sync_api import sync_playwright
R = pathlib.Path(__file__).resolve().parent.parent; OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
if len(sys.argv) > 2: U = sys.argv[2]
else:
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(R))); threading.Thread(target=s.serve_forever, daemon=True).start(); U = f'http://127.0.0.1:{s.server_port}/'
bad = []
def ck(c, m):
    print('ok ' if c else '✗  ', m)
    if not c: bad.append(m)
def shot(g, n):
    if OUT: g.screenshot(path=str(OUT / n), full_page=True)
SCAN = """()=>{var r=[];showView('quiz');S.ans={};Object.keys(S.data.indicators).forEach(id=>{S.cfg.inds=[id];S.cfg.count=0;S.cfg.order='seq';buildQs();S.qs.forEach((q,i)=>{S.idx=i;renderQ();var t=textOf(q),n=id+' '+q.year+' '+q.no;
 if(!t)r.push('沒文字 '+n);else if(document.querySelectorAll('.ans-btn').length!==t.o.length)r.push('選項數 '+n);else if(+atob(q.answer)>t.o.length)r.push('答案超出選項 '+n);
 if(document.documentElement.scrollWidth>innerWidth||[...document.querySelectorAll('.ans-btn,.q-text')].some(x=>x.scrollWidth>x.clientWidth+1))r.push('超出 '+n)})});
 S.qs=[];Object.keys(S.data.indicators).forEach(id=>S.data.indicators[id].questions.forEach(q=>S.qs.push(Object.assign({id:id},q))));S.cfg.inds=Object.keys(S.data.indicators);
 document.getElementById('v-result').style.display='';var b=document.getElementById('result-body');S.qs.forEach(q=>{var t=textOf(q);if(!t)return;b.innerHTML='<div class="card"><div class="wrong-item"><div class="wrong-text">'+XT.stem(q,t)+XT.review(t,1,2)+'</div></div></div>';if(document.documentElement.scrollWidth>innerWidth)r.push('結果頁超出 '+q.year+q.no+q.id)});return r}"""
with sync_playwright() as p:
    b = p.chromium.launch(); err = []
    def page(w, q='', block=()):
        g = b.new_page(viewport=dict(width=w, height=844)); g.on('pageerror', lambda e: 'imgError' in str(e) or err.append(str(e)))
        for x in ('**/script.google.com/**',) + tuple(block): g.route(x, lambda r: r.abort())
        g.goto(U + q); g.wait_for_function('S.data', timeout=30000); return g
    t = json.loads(page(1280).evaluate("fetch('./exam_text.json').then(r=>r.text())")); ck(len(t) == 765 and all(set(v) == {'s', 'o'} for v in t.values()) and '#' not in json.dumps(t), '765 題文字，不含答案')
    for w in (1280, 820, 390):
        r = page(w, block=('**/exam/img/**', '**/drive.google.com/**')).evaluate(SCAN); ck(not r, f'{w} 寬：每題和結果頁都沒有超出、選項數正確 {r[:5]}')
    # 照學生的操作走一遍：開派題連結 → 填姓名 → 第 1 題答錯，其他答對
    def run(g, n_wrong=1):
        g.fill('#i-name', '測試'); g.click('#btn-start'); n = g.evaluate('S.qs.length')
        for k in range(n):
            a = g.evaluate('+atob(S.qs[S.idx].answer)'); c = a if k >= n_wrong else a % 2 + 1
            g.dblclick(f'.ans-btn:nth-child({c})') if k == 0 else g.click(f'.ans-btn:nth-child({c})')
            g.wait_for_function(f"S.idx==={k+1}"); g.wait_for_timeout(450 if k == 0 else 0)
            if k == 0: ck(g.evaluate('S.idx') == 1, '連點兩下不會跳題')
        return n
    g = page(390, '?indicators=DC-4-1-1&count=all&order=seq'); n = run(g); g.wait_for_timeout(1500)
    ck(g.inner_text('.big-score') == f'{n-1} / {n}', f'分數 {n-1}/{n}'); ck(g.locator('.wrong-item').count() == 1 and '正確答案' in g.inner_text('.xt-ops .yes') and '你選的' in g.inner_text('.xt-ops .no'), '答錯的題目標出兩個選項'); shot(g, '學生網站_結果.png')
    g = page(390, '?indicators=DC-4-1-1&count=all&order=seq'); g.fill('#i-name', '測試'); g.click('#btn-start'); g.wait_for_timeout(2000); shot(g, '學生網站_題目有圖.png')
    ck(g.evaluate("(document.querySelector('.xt-fig')||{}).naturalWidth>0"), '題目的圖有出來'); g.click('.xt-paper-btn'); g.wait_for_timeout(2000); ck(g.evaluate("document.querySelector('.xt-paper img').naturalWidth>0"), '看原卷打得開')
    g = page(820, '?indicators=NC-4-5-2&count=all&order=seq'); g.fill('#i-name', '測試'); g.click('#btn-start'); g.wait_for_timeout(500); shot(g, '學生網站_題目.png')
    g = page(390, '?indicators=DC-4-1-1&count=all&order=seq', ('**/math-guide/**',)); g.fill('#i-name', '測試'); g.click('#btn-start'); g.wait_for_timeout(6000); ck(g.evaluate("(document.querySelector('.xt-paper img')||{}).naturalWidth>0"), '校內主機連不上：自動改用雲端截圖')
    g = page(390, '?indicators=NC-4-5-2&count=all&order=seq', ('**/exam_text.json*',)); g.fill('#i-name', '測試'); g.click('#btn-start'); g.wait_for_timeout(4000); ck(g.locator('.ans-btn').count() == 4 and g.evaluate("document.getElementById('q-img').naturalWidth>0"), '文字檔載不到：照舊用圖片出題')
    ck(not err, f'沒有新的程式錯誤 {err[:3]}'); b.close()
print('全部通過' if not bad else f'{len(bad)} 項沒過'); sys.exit(bool(bad))

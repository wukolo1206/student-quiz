/* 文字題：題目文字、圖、選項、看原卷。題目文字在 exam_text.json（不含答案），由 31_學扶數學/scripts/exam_text.py 產生。
   圖和原卷用互動引導已上線的檔案；圖載不到就改看原卷，再不行用 quiz_data.json 的雲端硬碟截圖。
   寫法：{9/4} 分數、{2 3/5} 帶分數、**字** 底線、~AB~ 上橫線、[1000] 方框、<10> 圓圈、[直 753 - 28 725] 直式。「@」＝選項畫在圖裡 */
(function () {
  var BASE = 'https:/' + '/teacherwu.xdai.tw/math-guide/exam/img/', data = null;
  var SIGN = { '+': '＋', '-': '－', x: '×' };
  function year(q) { var m = String(q.year).match(/^(\d+)年0?5月$/); return m ? m[1] : ''; }
  function grade(q) { return q.grade || '3'; }
  function get(q) { return data && data[grade(q) + '-' + year(q) + '-' + q.no] || null; }
  function src(q, kind) { return BASE + 'g' + grade(q) + '/' + year(q) + '-' + (q.no < 10 ? '0' : '') + q.no + kind + '.webp'; }
  function attr(s) { return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;'); }
  function rich(s) {
    return s.replace(/\[直 (\d+) (\S) (\d+) ([^\]]+)\]/g, '\u0003$1\u0004$2\u0004$3\u0004$4\u0005')
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/\[([^\]]+)\]/g, '<span class="xt-bx">$1</span>').replace(/&lt;(\d+)&gt;/g, '<span class="xt-bx rd">$1</span>')
      .replace(/\{(?:(\d+) )?([\d□（）　×]+)\/([\d□（）　×]+)\}/g, function (m, w, a, b) {
        return '<span class="xt-mix" role="img" aria-label="' + (w ? w + ' 又 ' : '') + b + ' 分之 ' + a.replace('（　）', '空格') + '">' + (w || '')
          + '<span class="xt-fr"><span>' + a + '</span><span>' + b + '</span></span></span>';
      })
      .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/~(.+?)~/g, '<span class="xt-ov">$1</span>').replace(/　答：/g, '<br>答：')
      .replace(/\u0003(.*?)\u0004(.*?)\u0004(.*?)\u0004(.*?)\u0005/g, function (m, a, o, b, c) {
        return '<span class="xt-col"><span>' + a + '</span><span><i>' + (SIGN[o] || o) + '</i>' + b + '</span><span>' + c + '</span></span>';
      });
  }
  function stem(q, t) {
    return '<div class="xt" data-paper="' + src(q, '') + '" data-drive="' + attr(q.imageUrl) + '">' + t.s.map(function (l) {
      return l === '[圖]' ? '<img class="xt-fig" src="' + src(q, 'f') + '" alt="' + attr(q.year) + '第 ' + q.no + ' 題的圖" onload="XT.fit(this)" onerror="XT.figFail(this)">' : '<p>' + rich(l) + '</p>';
    }).join('') + '<button type="button" class="xt-paper-btn" onclick="XT.paper(this)">看原卷</button><div class="xt-paper" style="display:none"></div></div>';
  }
  function label(t, k) { return '<b>(' + (k + 1) + ')</b>' + (t.o[k] === '@' ? '' : '<span>' + rich(t.o[k]) + '</span>'); }
  // 短的排兩欄，長的一個一列，看圖選的只有編號
  function layout(t) {
    if (t.o[0] === '@') return 'xt-n4';
    var m = Math.max.apply(null, t.o.map(function (s) { return s.replace(/\[直[^\]]*\]/, '直式').replace(/\{[^}]*\}|\[\d+\]|<\d+>/g, '口口').replace(/[*~]/g, '').length; }));
    return m <= 9 ? '' : 'xt-n1';
  }
  // 答錯的題目：標出學生選的和正確的
  function review(t, mine, right) {
    return '<ol class="xt xt-ops">' + t.o.map(function (o, k) {
      k++; var tag = k === right ? '正確答案' : k === mine ? '你選的' : '';
      return o === '@' && !tag ? '' : '<li class="' + (k === right ? 'yes' : k === mine ? 'no' : '') + '">' + label(t, k - 1) + (tag ? '<em>' + tag + '</em>' : '') + '</li>';
    }).join('') + '</ol>';
  }
  function fit(img) { img.style.width = Math.round(img.naturalWidth * 0.55) + 'px'; }   // 圖檔是 3 倍密度
  function figFail(img) {
    var btn = img.closest('.xt').querySelector('.xt-paper-btn');
    img.outerHTML = '<div class="xt-note">圖載不到，請看下面的原卷。</div>';
    if (btn.textContent === '看原卷') paper(btn);
  }
  function paper(btn) {
    var box = btn.nextElementSibling, d = btn.parentNode.dataset, show = box.style.display === 'none';
    box.style.display = show ? '' : 'none'; btn.textContent = show ? '收起原卷' : '看原卷';
    if (!show || box.firstChild) return;
    var img = new Image(); img.alt = '原卷的題目';
    img.onerror = function () { img.onerror = function () { box.innerHTML = '<div class="xt-note">原卷載不到，請檢查網路連線。</div>'; }; img.src = d.drive; };
    img.src = d.paper; box.appendChild(img);
  }
  // 載入題目文字；8 秒內載不到就照舊用圖片出題
  function load() {
    return Promise.race([
      fetch('./exam_text.json?t=' + Date.now()).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) { data = d; }),
      new Promise(function (ok) { setTimeout(ok, 8000); })
    ]).catch(function () {});
  }
  window.XT = { load: load, get: get, stem: stem, label: label, layout: layout, review: review, rich: rich, fit: fit, figFail: figFail, paper: paper, src: src };
})();

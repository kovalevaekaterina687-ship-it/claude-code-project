import re,json,base64,sys,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read()
css=src[src.index('<style>')+7:src.index('</style>')]
body=src[src.index('<body>')+6:src.index('<script>')]
js=src[src.index('<script>')+8:src.index('</script>')]
def R(s,a,b,n=1):
    assert s.count(a)==n,(s.count(a),a[:60]); return s.replace(a,b)
css=css[css.index('*/')+2:]
css=R(css,':root{',':host{display:block;')
css=re.sub(r'html\{[^}]*\}\n','',css)
css=R(css,'body{margin:0;background:var(--night);color:var(--white);font:16px/1.6 Montserrat,Arial,sans-serif;overflow-x:clip}',
 '.wm{position:relative;margin:0;background:var(--night);color:var(--white);font:16px/1.6 Montserrat,Arial,sans-serif;overflow:hidden;text-align:left;-webkit-font-smoothing:antialiased}\n.content{position:relative;z-index:1}')
css=R(css,'.sky{position:fixed;inset:0;z-index:-1;','.sky{position:absolute;inset:0;z-index:0;')
css=R(css,'.sky svg{width:100%;height:100%}','.stars{position:absolute;inset:0;z-index:0;background-repeat:repeat;background-size:1600px 1000px;pointer-events:none}')
css=re.sub(r'\.masonry[^\n]*\n','',css)
css=re.sub(r'@media\(max-width:600px\)\{\.masonry[^\n]*\n','',css)
img='data:image/jpeg;base64,'+base64.b64encode(open(os.path.join(ROOT,'tools','about_small.jpg'),'rb').read()).decode()
body=R(body,'src="img/about.jpg"','src="'+img+'"')
body=R(body,'<div class="sky" aria-hidden="true"><svg id="sky" preserveAspectRatio="xMidYMid slice" viewBox="0 0 1600 1000"></svg></div>\n','')
tpl='<style>'+css+'</style><div class="wm"><div class="sky" aria-hidden="true"></div><div class="stars" id="stars" aria-hidden="true"></div><div class="content">'+body+'</div></div>'
js=js.replace('document.getElementById','R.getElementById').replace('document.querySelectorAll','R.querySelectorAll')
js=R(js,"document.addEventListener('click'","R.addEventListener('click'")
js=R(js,"R.getElementById('sky').innerHTML = sky;",
 "R.getElementById('stars').style.backgroundImage='url(\"data:image/svg+xml,'+encodeURIComponent('<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"1600\" height=\"1000\" viewBox=\"0 0 1600 1000\">'+sky+'</svg>')+'\")';")
js=R(js,"R.querySelectorAll('[data-plan]').forEach(a=>a.addEventListener('click',()=>{sel.value=a.dataset.plan}));",
 "R.querySelectorAll('[data-plan]').forEach(a=>a.addEventListener('click',e=>{const u=(LINKS[a.dataset.plan]||'').trim();if(u){e.preventDefault();e.stopPropagation();window.location.href=u;return}sel.value=a.dataset.plan}));")
assert 'document.' not in js.replace('document.head',''), [m for m in re.findall(r'document\.\w+',js)]
anchor="""
  // ссылки внутри блока
  R.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;const t=R.getElementById(a.getAttribute('href').slice(1));if(t){e.preventDefault();t.scrollIntoView({behavior:'smooth',block:'start'})}});
"""
out='''<!-- Лендинг «Карта желаний 2027» для GetCourse.
     Вставьте весь этот код в блок «HTML-код» (раздел «Другое») на странице GetCourse.
     Ссылки на оплату тарифов впишите ниже в LINKS, между кавычками. -->
<div id="wishmap-2027"></div>
<script>
(function(){
  var LINKS = {
    "Участие — 29 €": "",
    "Карта и ритуал — 59 €": "",
    "Личная работа с Инессой — 329 €": ""
  };
  var host = document.getElementById('wishmap-2027');
  if (!host || host.shadowRoot || !host.attachShadow) return;
  if (!document.querySelector('link[data-wm-fonts]')) {
    var l = document.createElement('link'); l.rel = 'stylesheet'; l.setAttribute('data-wm-fonts','1');
    l.href = 'https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,400;1,500&family=Montserrat:wght@300;400;600;700&display=swap';
    document.head.appendChild(l);
  }
  var R = host.attachShadow({mode:'open'});
  R.innerHTML = '''+json.dumps(tpl,ensure_ascii=False).replace('</','<\\/')+''';
'''+anchor+js+'''
})();
</script>
'''
open(os.path.join(ROOT,'getcourse','getcourse-block.html'),'w',encoding='utf-8').write(out)
open(os.path.join(ROOT,'getcourse','preview.html'),'w',encoding='utf-8').write('<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Проверка блока</title><style>body{margin:0;font-family:Georgia,serif;color:red;background:#fff}h1,h2,h3{color:green;font-size:12px}a{color:orange}*{box-sizing:content-box}</style></head><body><header style="padding:20px;background:#eee">Шапка GetCourse</header>'+out+'<footer style="padding:20px;background:#eee">Подвал GetCourse</footer></body></html>')
print(len(out))

import re, html, sys
md=open('/tmp/book/doc.md',encoding='utf-8').read()
def inline(t):
    t=html.escape(t,quote=False).replace('\\[','[').replace('\\]',']')
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t); t=re.sub(r'\*(.+?)\*',r'<i>\1</i>',t)
    t=re.sub(r'"([^"]*)"',r'“\1”',t)
    return t
# ---------- parse themes table
themes={}
for m in re.finditer(r'^\| (\d+) \| ([^|]+) \| ([^|]+) \|$',md,re.M): themes[int(m.group(1))]=(m.group(2).strip(),m.group(3).strip())
questions={}
for m in re.finditer(r'^### Semana (\d+) · [^\n]+\n\n\*Pergunta da semana: ([^*]+)\*',md,re.M): questions[int(m.group(1))]=m.group(2).strip()
# ---------- parse manuscript
sec=md[md.index('## 7. Manuscrito'):md.index('## 8. Notas')]
import glob
for f in sorted(glob.glob('/home/claude/book/weeks/*.md')):
    if int(f[-5:-3])>4: sec+='\n\n'+open(f,encoding='utf-8').read().strip()+'\n'
blocks=re.split(r'^### ',sec,flags=re.M)[1:]
weeks=[]
for b in blocks:
    head,_,body=b.partition('\n')
    paras=[p.strip() for p in body.strip().split('\n\n') if p.strip()]
    if head.startswith('Abertura') or ' · Abertura' in head:
        n=1 if head.startswith('Abertura') else int(re.match(r'Semana (\d+)',head).group(1))
        intro=[p for p in paras if not p.startswith('**Pergunta') and not p.startswith('**Para grupos')]
        grp=[p for p in paras if p.startswith('**Para grupos')]
        weeks.append({'n':n,'intro':intro,'grupos':grp[0].replace('**Para grupos:**','').strip() if grp else '','days':[]})
    else:
        date,_,title=head.partition(' — ')
        d={'date':date,'title':title,'refl':[]}
        cur=None
        for p in paras:
            m=re.match(r'\*\*(Texto principal|Contexto|Reflexão|Na prática|Exame pessoal|Desafio do dia|Oração[^*]*|Anotações)[.:]?\*\*\s*(.*)',p,re.S)
            if m:
                k=m.group(1); v=m.group(2)
                if k=='Texto principal':
                    parts=re.split(r'\s*·\s*\*\*Leia também:\*\*\s*',v); d['ref']=parts[0]; d['also']=parts[1] if len(parts)>1 else ''
                elif k=='Reflexão': d['refl'].append(v); cur='refl'
                elif k.startswith('Oração'): d['oracao']=v; d['olabel']=k
                else: d[k]=v; cur=None
            elif cur=='refl': d['refl'].append(p)
        weeks[-1]['days'].append(d)
nota=md[md.index('### Nota do autor'):md.index('### Sobre o autor')]
nota_paras=[p.strip() for p in nota.split('\n\n')[1:] if p.strip()]
# ---------- html helpers
pages=[]
def page(content,cls='',folio=True,head=None):
    pages.append((content,cls,folio,head))
LBL='lbl'
def runhead(wk,date):
    return f'<div class="rh"><span>Semana {wk} · {html.escape(themes[wk][1])}</span><span>{date}</span></div>'
months={'janeiro':'JAN'}
def short(date):
    m=re.search(r'(\d+º?) de (\w+)',date); return f"{m.group(1)} {months.get(m.group(2),m.group(2)[:3].upper())}"
rings_big='''<svg class="rings" viewBox="0 0 420 420" aria-hidden="true"><circle cx="210" cy="210" r="5" fill="#C9A24A"/><circle cx="210" cy="210" r="26" fill="none" stroke="#C9A24A" stroke-width="1.5" opacity=".95"/><circle cx="210" cy="210" r="56" fill="none" stroke="#C9A24A" stroke-width="1.25" opacity=".75"/><circle cx="210" cy="210" r="94" fill="none" stroke="#C9A24A" opacity=".55"/><circle cx="210" cy="210" r="140" fill="none" stroke="#C9A24A" opacity=".38"/><circle cx="210" cy="210" r="196" fill="none" stroke="#C9A24A" opacity=".22"/></svg>'''
def orn(c='#7A5C17'): return f'<svg class="orn" viewBox="0 0 30 30" aria-hidden="true"><circle cx="15" cy="15" r="2.5" fill="{c}"/><circle cx="15" cy="15" r="8" fill="none" stroke="{c}"/><circle cx="15" cy="15" r="14" fill="none" stroke="{c}" opacity=".5"/></svg>'
# cover
page(f'''{rings_big}<div class="ctop"><div class="dev">Devocional</div><div class="rule"></div><div class="sub365">365 dias empreendendo com Deus</div></div>
<div class="ctitle"><h1>Fiel no<br>Pouco</h1><p>Sabedoria bíblica para líderes e empresários</p></div>
<div class="cfoot"><div class="hr"></div><p class="verse">“Quem é fiel no pouco também é fiel no muito.”<br><span>LUCAS 16.10</span></p><p class="author">Robson Dieyson</p></div>''','dark cover',False)
# title page
page('''<div class="tp"><p class="lbl">Devocional</p><h1>Fiel no Pouco</h1><p class="tps">365 dias empreendendo com Deus<br>Sabedoria bíblica para líderes e empresários</p>'''+orn()+'''<p class="tpa">Robson Dieyson</p><p class="tpn">Edição completa · 1º de janeiro a 31 de dezembro de 2027</p></div>''','',False)
# sumário
def sumpage(rng,title):
    rows=''.join(f'<tr><td class="n">{n}</td><td>{html.escape(themes[n][1])}</td><td class="p">{html.escape(themes[n][0])}</td></tr>' for n in rng)
    return f'<p class="lbl">{title}</p><h2>Os 52 temas do ano</h2><table class="sum">{rows}</table>'
movs={1:'I. Raízes',14:'II. Tronco',27:'III. Ramos',40:'IV. Frutos'}
page(sumpage(range(1,27),'Sumário'))
page(sumpage(range(27,53),'Sumário')+'<p class="sumend"><b>31 de dezembro</b> · Ebenézer: até aqui nos ajudou o Senhor</p>')
# como usar
page('''<p class="lbl">Antes de começar</p><h2>Como usar este livro</h2>
<p>Cada semana gira em torno de um tema e começa numa sexta-feira, para que você entre no fim de semana já pensando nele e chegue à segunda-feira com ele amadurecido. O ano cresce como a árvore do Salmo 1, em quatro movimentos: <b>Raízes</b> (a vida com Deus e o caráter), <b>Tronco</b> (a firmeza que sustenta a obra), <b>Ramos</b> (a vida que alcança as pessoas) e <b>Frutos</b> (o que permanece).</p>
<p>Cada dia ocupa duas páginas e leva cerca de cinco minutos:</p>
<ul><li><b>Texto bíblico</b>: leia-o na sua Bíblia antes de tudo.</li><li><b>Contexto</b>: o sentido original da passagem.</li><li><b>Reflexão</b>: o que o texto revela sobre Deus e sobre nós.</li><li><b>Na prática</b>: a ponte para o mundo dos negócios.</li><li><b>Exame pessoal e desafio do dia</b>: uma pergunta honesta e uma ação possível em 24 horas.</li><li><b>Oração e anotações</b>: para responder a Deus e registrar o que ele está fazendo.</li></ul>
<p>Leia antes de abrir o e-mail ou as mensagens. A ordem importa: primeiro Deus, depois o mercado. Se você faz parte de um grupo de empresários, sócios ou líderes, a abertura de cada semana traz perguntas para conversar juntos.</p>''')
# weeks
MOV={1:('I. Raízes','A vida com Deus e o caráter','“Ele é como árvore plantada junto a corrente de águas.” Salmo 1.3'),14:('II. Tronco','A firmeza que sustenta a obra','“Arraigados e alicerçados em amor.” Efésios 3.17'),27:('III. Ramos','A vida que alcança as pessoas','“Eu sou a videira, vós, os ramos.” João 15.5'),40:('IV. Frutos','O que permanece','“Para que vades e deis fruto, e o vosso fruto permaneça.” João 15.16')}
def movof(n): return MOV[max(k for k in MOV if k<=n)]
for w in weeks:
    n=w['n']; per,theme=themes[n]
    if n in MOV:
        a,b,v=MOV[n]; vt,_,vr=v.rpartition('” ')
        page(f'''{rings_big}<div class="mov"><p class="lbl gold">Movimento</p><h1>{a}</h1><p class="ms">{b}</p><div class="hrg"></div><p class="mv">{vt}”<br><span>{vr.upper()}</span></p></div>''','dark movp',False)
    q=questions.get(n,'')
    intro=''.join(f'<p>{inline(p)}</p>' for p in w['intro'])
    page(f'''<p class="lbl gold">{movof(n)[0]} · {movof(n)[1]}</p><div class="wkn"><span class="big">{n}</span><span class="wl"><b>SEMANA</b><br>{html.escape(per)} de 2027</span></div>
<h2>{html.escape(theme)}</h2><p class="q">{html.escape(q[0].upper()+q[1:])}</p><div class="hrg"></div>{intro}<p class="grp"><b>Para grupos.</b> {inline(w["grupos"])}</p>''','dark wk',False)
    for d in w['days']:
        rh=runhead(n,short(d['date']))
        wd,_,rest=d['date'].partition(', ')
        also=f'<span class="pill o">Leia também: {html.escape(d["also"])}</span>' if d['also'] else ''
        refl=''.join(f'<p>{inline(p)}</p>' for p in d['refl'])
        page(f'''{rh}<p class="lbl day">{html.escape(wd)} · {html.escape(rest)}</p><h3>{inline(d["title"])}</h3>
<div class="pills"><span class="pill">{html.escape(d["ref"])}</span>{also}</div>
<p class="lbl s">Contexto</p><p>{inline(d["Contexto"])}</p><p class="lbl s">Reflexão</p>{refl}''',head=True)
        page(f'''{rh}<p class="lbl s first">Na prática</p><p>{inline(d["Na prática"])}</p>
<div class="box f"><p class="lbl">Exame pessoal</p><p>{inline(d["Exame pessoal"])}</p></div>
<div class="box"><p class="lbl">Desafio do dia</p><p>{inline(d["Desafio do dia"])}</p></div>
<p class="lbl s">{html.escape(d["olabel"])}</p><p class="ora">{inline(d["oracao"])}</p><div class="grow"></div>
<div class="notes"><p class="lbl">Anotações</p><div class="ln"></div><div class="ln"></div><div class="ln"></div><div class="ln"></div></div>''',head=True)
# nota do autor
np_=[p for p in nota_paras if not p.startswith('**Robson')]
half=4
page('<p class="lbl">Nota do autor</p><h2>Entre o bisturi e a Palavra</h2>'+''.join(f'<p>{inline(p)}</p>' for p in np_[:half]))
page(''.join(f'<p>{inline(p)}</p>' for p in np_[half:])+'<p class="sig">Robson Dieyson</p><p class="sigd">Curitiba, novembro de 2026</p>')
# sobre o autor
page('''<div class="about"><p class="lbl">Sobre o autor</p><div class="ph"><img src="file:///home/claude/autor.jpg" alt="Robson Dieyson"></div><h2>Robson Dieyson</h2><div class="rule2"></div>
<p>Médico ginecologista, atua em Curitiba (PR) há 18 anos. Dedica-se à cirurgia minimamente invasiva, com videolaparoscopia, histeroscopia e cirurgia robótica, e tem ênfase no tratamento de endometriose, miomas e infertilidade. Já realizou mais de mil cirurgias.</p>
<p>À frente do próprio consultório, conhece de perto os desafios de quem precisa unir excelência profissional, liderança de equipe e administração financeira. Acredita que o trabalho é lugar de adoração e que o maior sucesso de um profissional é honrar a Deus em tudo o que faz.</p>
<p>Cristão, é casado há 19 anos com Edilene e pai da Pietra e da Valentina.</p><p class="ig">@drrobsondieyson</p></div>''')
# back cover
bul=''.join(f'<li>{orn("#C9A24A")}<span>{t}</span></li>' for t in ['A presença de Deus acima dos resultados','O caráter acima da reputação','A obediência acima das oportunidades','O propósito acima do lucro'])
page(f'''<h2 class="bt">Fiel no Pouco</h2><p>Você não precisa escolher entre ser um empresário competente e um cristão fiel. Ao longo de 365 dias, este devocional percorre 52 temas de gestão e liderança à luz das Escrituras, com leituras de cerca de cinco minutos, contexto bíblico honesto e aplicações concretas para a sua semana de trabalho.</p>
<p class="lbl gold">Em cada página, quatro convicções</p><ul class="conv">{bul}</ul><p class="it">Fidelidade a Deus não garante riqueza. Ela forma algo maior: uma vida e uma empresa que honram Aquele a quem pertencem.</p>
<div class="grow"></div><div class="bfoot"><div><p class="lbl gold">Devocional · Liderança cristã</p><p class="sm">[LOGO DA EDITORA]</p></div><div class="isbn">[ISBN e código<br>de barras]</div></div>''','dark back',False)
# ---------- render
CSS=open('/tmp/book/book.css',encoding='utf-8').read()
out=[]
for i,(c,cls,folio,head) in enumerate(pages,1):
    f=''
    if folio:
        side='r' if i%2 else 'l'
        f=f'<div class="fol {side}"><span class="num">{i}</span><span class="bk">Fiel no Pouco</span></div>'
    out.append(f'<section class="page {cls}" data-p="{i}">{c}{f}</section>')
doc=f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>Fiel no Pouco — Devocional 2027</title><style>{CSS}</style></head><body>{''.join(out)}
<script>window.addEventListener('load',()=>{{const bad=[];document.querySelectorAll('.page').forEach(p=>{{if(p.scrollHeight>p.clientHeight+1)bad.push(p.dataset.p+':'+(p.scrollHeight-p.clientHeight))}});document.body.setAttribute('data-overflow',bad.join(','))}});</script></body></html>'''
open('/tmp/book/book.html','w',encoding='utf-8').write(doc)
print('pages',len(pages),'weeks',[ (w['n'],len(w['days'])) for w in weeks])

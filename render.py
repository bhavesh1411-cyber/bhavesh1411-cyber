#!/usr/bin/env python3
import os,json,html,math,random
from pathlib import Path
from datetime import date,timedelta
ROOT=Path(__file__).resolve().parent.parent; P=ROOT/'profile'; C=P/'cards'; STATIC=os.getenv('STATIC')=='1'
D=json.load(open(P/'data.json',encoding='utf8')); CAL=json.load(open(P/'cache/contributions.json',encoding='utf8'))
BG='#0F1012'; BD='#26292E'; TX='#F3EEE6'; MU='#A29C94'; OR='#FF8A3D'; BU='#FFD45C'; SA='#8FD694'; BL='#FF9EB1'
def e(x): return html.escape(str(x),quote=True)
def anim():
 return '' if STATIC else '''@keyframes pulse{50%{opacity:.35;transform:scale(.94)}}@keyframes spin{to{transform:rotate(360deg)}}@keyframes spinR{to{transform:rotate(-360deg)}}@keyframes bob{50%{transform:translateY(-9px)}}@keyframes sweep{0%{transform:translateX(-300px)}100%{transform:translateX(1500px)}}@keyframes type{0%,12%{opacity:0}18%,82%{opacity:1}90%,100%{opacity:0}}@keyframes drop{0%,8%{opacity:0;transform:translateY(-45px) scale(.7)}18%{opacity:1;transform:translateY(4px) scale(1.08)}23%,78%{transform:none;opacity:1}92%,100%{opacity:0;transform:scale(1.4)}}@keyframes grow{0%,8%{transform:scaleY(.03);opacity:.2}30%,85%{transform:scaleY(1);opacity:1}100%{transform:scaleY(.03);opacity:.2}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}'''
def shell(w,h,title,body,defs=''):
 return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{e(title)}</title><defs><linearGradient id="warm"><stop stop-color="{OR}"/><stop offset=".5" stop-color="{BU}"/><stop offset="1" stop-color="{SA}"/></linearGradient><linearGradient id="metal" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".18" stop-color="#D9D0C2"/><stop offset=".55" stop-color="#8C8377"/><stop offset="1" stop-color="#393A3D"/></linearGradient><filter id="shadow"><feDropShadow dx="0" dy="10" stdDeviation="10" flood-opacity=".35"/></filter>{defs}</defs><style>text{{font-family:ui-sans-serif,system-ui,-apple-system,'Segoe UI',sans-serif}}.mono{{font-family:ui-monospace,Consolas,monospace}}.muted{{fill:{MU}}}.label{{fill:{MU};font-size:13px;font-weight:700;letter-spacing:1.7px}}{anim()}</style><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="18" fill="{BG}" stroke="{BD}" stroke-width="2"/><circle cx="{w-80}" cy="70" r="170" fill="{OR}" opacity=".035"/>{body}</svg>'''
def metrics():
 ds={date.fromisoformat(k):v['count'] for k,v in CAL['days'].items()}; dates=sorted(ds); longest=cur=0; ls=le=None; run=0; rs=None
 for d in dates:
  if ds[d]:
   if not rs: rs=d
   run+=1
   if run>longest: longest=run;ls=rs;le=d
  else: run=0;rs=None
 cursor=dates[-1]
 while ds.get(cursor,0): cur+=1;cursor-=timedelta(days=1)
 recent=[(d,ds[d]) for d in dates if d>=dates[-1]-timedelta(days=59)]
 return ds,cur,longest,ls,le,recent
DS,CUR,LONG,LS,LE,REC=metrics()
def header():
 # contribution halo
 weeks=[]; dates=sorted(DS); start=dates[0]
 for wi in range(52): weeks.append(sum(DS.get(start+timedelta(days=wi*7+j),0) for j in range(7)))
 mx=max(weeks) or 1; bars=[]
 for i,v in enumerate(weeks):
  a=2*math.pi*i/52; r1=118; r2=126+24*math.sqrt(v/mx); x1=181+math.cos(a)*r1;y1=190+math.sin(a)*r1;x2=181+math.cos(a)*r2;y2=190+math.sin(a)*r2
  col=OR if v/mx>.7 else BU if v/mx>.35 else SA if v else BD
  bars.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="4" stroke-linecap="round"/>')
 stats=[('REPOS',D['profile']['public_repositories']),('FOLLOWERS',D['profile']['followers']),('STARS',sum(p['stars'] for p in D['projects'])),('YEAR',CAL['total_last_year'])]
 ss=''.join(f'<g transform="translate({390+i*190},300)"><text class="label">{k}</text><text y="43" fill="{TX}" font-size="34" font-weight="800">{v}</text></g>' for i,(k,v) in enumerate(stats))
 roles=['B.Tech CSE Student','Learning C','Building for the Web','Exploring Development with AI']; rr=''.join(f'<text x="390" y="205" fill="{OR}" font-size="22" class="mono" style="animation:type 12s infinite;animation-delay:{-i*3}s;opacity:0">{e(r)}</text>' for i,r in enumerate(roles))
 body=f'''<g>{''.join(bars)}<circle cx="181" cy="190" r="108" fill="none" stroke="url(#warm)" stroke-width="5" stroke-dasharray="110 16" style="transform-origin:181px 190px;animation:spin 14s linear infinite"/><circle cx="181" cy="190" r="91" fill="#191B1F" stroke="{BD}"/><text x="181" y="207" text-anchor="middle" fill="{TX}" font-size="54" font-weight="900">BG</text><circle cx="248" cy="255" r="9" fill="{SA}" stroke="{BG}" stroke-width="4" style="animation:pulse 2s infinite"/></g><text x="390" y="70" class="label mono">~/github $ whoami</text><text x="390" y="145" fill="{TX}" font-size="62" font-weight="900">Bhavesh Gupta</text>{rr}<rect x="390" y="218" width="11" height="25" fill="{OR}" style="animation:pulse 1s infinite"/><text x="390" y="265" fill="{MU}" font-size="18">UPES · 2026–2030  ·  currently learning C</text><line x1="390" y1="282" x2="1190" y2="282" stroke="{BD}"/>{ss}<text x="390" y="395" class="label mono">LEARNING · BUILDING · SHIPPING</text>'''
 return shell(1280,430,'Bhavesh Gupta animated profile header',body)
def about():
 qa=[('Who are you?','I’m Bhavesh — a B.Tech CSE student at UPES.'),('What are you learning?','C programming, one concept at a time.'),('What do you build?','Web experiences with AI-assisted workflows.'),('What is on your GitHub?','C practice, 100 Days Code, and Mist & Mug.'),('What matters now?','Learn deeply, build consistently, improve every iteration.'),('Where can I reach you?','GitHub, LinkedIn, LeetCode, or email.')]
 out='<text x="50" y="58" class="label mono">ABOUT.ME / CHAT</text><circle cx="1200" cy="51" r="6" fill="'+SA+'"/><text x="1182" y="56" text-anchor="end" class="muted" font-size="13">online · usually replies in a commit</text>'; y=95
 for i,(q,a) in enumerate(qa):
  out+=f'<g style="animation:bob 8s ease-in-out infinite;animation-delay:{-i*.5}s"><rect x="50" y="{y}" width="420" height="48" rx="16" fill="#1B1D21"/><text x="72" y="{y+31}" fill="{TX}" font-size="16">{e(q)}</text><rect x="420" y="{y+58}" width="810" height="54" rx="17" fill="{OR}"/><text x="445" y="{y+92}" fill="{BG}" font-size="16" font-weight="700">{e(a)}</text></g>'; y+=115
 return shell(1280,820,'About Bhavesh',out)
def tech():
 langs=sorted({l for p in D['projects'] for l in p['languages']}); items=langs+['GitHub','AI workflow']; rings=[(640,220,420,95),(640,345,330,78),(640,465,235,60)]; out='<text x="50" y="58" class="label mono">TECH ORBIT / VERIFIED + WORKFLOW</text>'
 for ri,(cx,cy,rx,ry) in enumerate(rings):
  out+=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{BD}" stroke-dasharray="8 9"/><g style="transform-origin:{cx}px {cy}px;animation:{"spin" if ri%2==0 else "spinR"} {22+ri*7}s linear infinite">'
  for j,it in enumerate(items):
   a=2*math.pi*(j+ri*.35)/len(items); x=cx+rx*math.cos(a);y=cy+ry*math.sin(a); col=[SA,OR,BU,BL][j%4]
   out+=f'<g filter="url(#shadow)"><circle cx="{x:.1f}" cy="{y:.1f}" r="35" fill="url(#metal)" stroke="#E9E1D6"/><circle cx="{x-10:.1f}" cy="{y-11:.1f}" r="7" fill="white" opacity=".65"/><text x="{x:.1f}" y="{y+6:.1f}" text-anchor="middle" fill="{BG}" font-size="15" font-weight="900">{e(it[:4])}</text></g>'
  out+='</g>'
 out+='<text x="640" y="570" text-anchor="middle" class="muted" font-size="15">Only verified repository languages plus the explicitly stated AI-assisted workflow are shown.</text>'
 return shell(1280,610,'Verified technology orbit',out)
def stats():
 vals=[('REPOS',D['profile']['public_repositories'],OR),('FOLLOWERS',D['profile']['followers'],SA),('STARS',sum(p['stars'] for p in D['projects']),BU),('CONTRIBUTIONS',CAL['total_last_year'],BL)]; mx=max(v for _,v,_ in vals) or 1; out='<text x="45" y="55" class="label mono">GITHUB / ISOMETRIC SIGNAL</text>'
 for i,(lab,v,col) in enumerate(vals):
  h=45+150*math.log1p(v)/math.log1p(mx); x=80+i*125; y=330-h
  out+=f'<g style="transform-origin:{x}px 330px;animation:grow 8s ease-in-out infinite;animation-delay:{-i*.5}s"><rect x="{x}" y="{y}" width="72" height="{h}" fill="{col}"/><path d="M{x} {y} l18 -12 h72 l-18 12z" fill="{TX}" opacity=".35"/><path d="M{x+72} {y} l18 -12 v{h} l-18 12z" fill="#000" opacity=".25"/></g><text x="{x+36}" y="{y-22}" text-anchor="middle" fill="{TX}" font-size="22" font-weight="800">{v}</text><text x="{x+36}" y="365" text-anchor="middle" class="label">{lab}</text>'
 out+=f'<g transform="translate(540 120)" style="transform-origin:70px 70px;animation:spinR 6s linear infinite"><circle cx="70" cy="70" r="68" fill="{BU}"/><circle cx="70" cy="70" r="54" fill="#C99C35"/><text x="70" y="84" text-anchor="middle" fill="{BG}" font-size="42" font-weight="900">B+</text></g><text x="610" y="300" text-anchor="middle" class="label">PROFILE ACTIVITY RANK</text><text x="610" y="326" text-anchor="middle" class="muted" font-size="12">custom visualization · not an official GitHub rank</text>'
 return shell(630,410,'GitHub stats',out)
def languages():
 totals={}
 for p in D['projects']:
  for k,v in p['languages'].items(): totals[k]=totals.get(k,0)+v
 total=sum(totals.values()); out='<text x="42" y="55" class="label mono">LANGUAGE / 3D DONUT</text>'; cx,cy=245,215;r=105; sw=52; circ=2*math.pi*r; off=0; cols=[OR,SA,BU,BL]
 for i,(k,v) in enumerate(sorted(totals.items(),key=lambda x:x[1],reverse=True)):
  pct=v/total; dash=circ*pct
  out+=f'<circle cx="{cx}" cy="{cy+10}" r="{r}" fill="none" stroke="#000" opacity=".3" stroke-width="{sw}" stroke-dasharray="{dash:.1f} {circ-dash:.1f}" stroke-dashoffset="{-off:.1f}" transform="rotate(-90 {cx} {cy+10})"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{cols[i%4]}" stroke-width="{sw}" stroke-dasharray="{dash:.1f} {circ-dash:.1f}" stroke-dashoffset="{-off:.1f}" transform="rotate(-90 {cx} {cy})"/>'; off+=dash
  out+=f'<circle cx="440" cy="{150+i*70}" r="7" fill="{cols[i%4]}"/><text x="460" y="{156+i*70}" fill="{TX}" font-size="18" font-weight="700">{e(k)}</text><text x="570" y="{156+i*70}" text-anchor="end" class="muted" font-size="16">{pct*100:.1f}%</text>'
 out+=f'<text x="{cx}" y="{cy+8}" text-anchor="middle" fill="{TX}" font-size="24" font-weight="900">BYTES</text>'
 return shell(630,410,'Most used languages',out)
def streak():
 flame='' if CUR==0 else f'<path d="M640 70 C600 125 628 158 650 175 C625 130 680 120 660 70 C710 115 710 170 640 195 C570 168 580 115 640 70Z" fill="{OR}" style="animation:pulse 2s infinite"/>'
 cards=[('CURRENT STREAK',f'{CUR} days',OR),('LONGEST STREAK',f'{LONG} days',BU),('LAST YEAR',f'{CAL["total_last_year"]:,}',SA)]; out='<text x="48" y="55" class="label mono">CONSISTENCY / CONTRIBUTION STREAK</text>'+flame
 for i,(k,v,c) in enumerate(cards):
  x=70+i*400; out+=f'<rect x="{x}" y="105" width="350" height="145" rx="20" fill="#17191D" stroke="{BD}"/><text x="{x+25}" y="145" class="label">{k}</text><text x="{x+25}" y="205" fill="{c}" font-size="36" font-weight="900">{v}</text>'
 return shell(1280,290,'Contribution streak',out)
def tetris():
 dates=sorted(DS); start=dates[0]; left=210;top=190;step=16; cols=['#1C1E22','#2E4429','#4C7A38',SA,BU,OR]; mx=max(DS.values()) or 1; cells=[]
 for idx,d in enumerate(dates):
  col=(d-start).days//7;row=(d.weekday()+1)%7;x=left+col*step;y=top+row*step;v=DS[d];lv=0 if v==0 else min(5,1+int(4*v/mx)); cells.append(f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{cols[lv]}" style="animation:drop 16s infinite;animation-delay:{idx*.006:.3f}s"><title>{d}: {v} contributions</title></rect>')
 peak=max(DS,key=DS.get); out=f'<text x="48" y="55" class="label mono">CONTRIBUTION TETRIS / {CAL["total_last_year"]} REAL CONTRIBUTIONS</text><line x1="{left}" y1="150" x2="1060" y2="150" stroke="{BD}" stroke-width="7" stroke-linecap="round"/><g style="animation:sweep 16s ease-in-out infinite"><rect x="{left}" y="139" width="45" height="22" rx="5" fill="{BU}"/><line x1="{left+22}" y1="161" x2="{left+22}" y2="185" stroke="{BU}" stroke-width="3"/><path d="M{left+12} 184 q10 18 20 0" fill="none" stroke="{OR}" stroke-width="3"/></g>{"".join(cells)}<text x="48" y="355" class="muted" font-size="15">Busiest day: {peak} · {DS[peak]} contributions</text><text x="48" y="392" class="label">LESS  ■  ■  ■  ■  ■  MORE</text>'
 return shell(1280,430,'Contribution Tetris',out)
def activity():
 mx=max(v for _,v in REC) or 1; pts=[]; front=[]; left=85;base=330;step=18
 for i,(d,v) in enumerate(REC):
  h=8+110*math.sqrt(v/mx) if v else 5;x=left+i*step;y=base-h;pts.append(f'{x},{y}');front.append(f'{x},{base}')
 poly=' '.join(pts+list(reversed(front))); ridge=' '.join(pts); peak=max(REC,key=lambda x:x[1]); pi=REC.index(peak); px=left+pi*step;py=base-(8+110*math.sqrt(peak[1]/mx) if peak[1] else 5)
 out=f'<text x="48" y="55" class="label mono">60-DAY ACTIVITY / EXTRUDED RIBBON</text><g opacity=".45">'+''.join(f'<line x1="80" y1="{y}" x2="1190" y2="{y}" stroke="{BD}"/>' for y in range(160,351,38))+f'</g><polygon points="{poly}" fill="{OR}" opacity=".28"/><polyline points="{ridge}" fill="none" stroke="url(#warm)" stroke-width="8" stroke-linejoin="round"/><circle cx="{px}" cy="{py}" r="8" fill="{BU}" style="animation:pulse 2s infinite"/><rect x="{min(px+12,1030)}" y="{max(py-42,80)}" width="160" height="34" rx="12" fill="{OR}"/><text x="{min(px+24,1042)}" y="{max(py-20,102)}" fill="{BG}" font-size="13" font-weight="800">PEAK {peak[1]} · {peak[0].strftime("%b %d")}</text><text x="48" y="395" class="muted" font-size="15">{sum(v for _,v in REC)} contributions across the latest 60 days in the cached public calendar.</text>'
 return shell(1280,430,'Recent contribution activity',out)
def trophies():
 vals=[('COMMITS*',CAL['total_last_year']),('STARS',sum(p['stars'] for p in D['projects'])),('REPOS',D['profile']['public_repositories']),('FOLLOWERS',D['profile']['followers'])]; out='<text x="48" y="55" class="label mono">TROPHY CABINET / DATA-SUPPORTED METRICS</text>'
 for i,(lab,v) in enumerate(vals):
  x=115+i*290; metal=BU if v>=20 else '#C7CDD4' if v>=5 else '#B87333'; out+=f'<g transform="translate({x} 95)" style="animation:bob {5+i}s ease-in-out infinite"><ellipse cx="70" cy="225" rx="75" ry="16" fill="#000" opacity=".25"/><rect x="18" y="190" width="104" height="35" rx="6" fill="#24262A"/><path d="M35 20 h70 v65 q0 62 -35 62 q-35 0 -35 -62z" fill="{metal}"/><path d="M35 42 h-24 q0 70 35 70M105 42 h24 q0 70 -35 70" fill="none" stroke="{metal}" stroke-width="13"/><rect x="61" y="142" width="18" height="48" fill="{metal}"/><text x="70" y="78" text-anchor="middle" fill="{BG}" font-size="24" font-weight="900">{v}</text><text x="70" y="215" text-anchor="middle" fill="{TX}" font-size="12" font-weight="800">{lab}</text></g>'
 out+='<text x="48" y="390" class="muted" font-size="13">*Contribution count is used as the available activity signal; no unsupported commit total is claimed.</text>'
 return shell(1280,420,'Trophy cabinet',out)
def project(p,i):
 col=[OR,BL,SA,BU][i%4]; desc=p['description']; lines=[];cur=''
 for w in desc.split():
  if len(cur)+len(w)>48: lines.append(cur);cur=w
  else:cur=(cur+' '+w).strip()
 if cur:lines.append(cur)
 txt=''.join(f'<tspan x="32" dy="{0 if j==0 else 24}">{e(l)}</tspan>' for j,l in enumerate(lines[:3])); body=f'<rect x="1" y="1" width="618" height="308" rx="18" fill="{col}"/><text x="32" y="48" fill="{BG}" font-size="12" font-weight="900">PUBLIC · {e(p["language"])}</text><text x="32" y="102" fill="{BG}" font-size="31" font-weight="900">{e(p["name"])}</text><text x="32" y="145" fill="{BG}" font-size="16">{txt}</text><rect x="32" y="246" width="170" height="34" rx="17" fill="{BG}" opacity=".12"/><text x="50" y="268" fill="{BG}" font-size="13" font-weight="800">OPEN REPOSITORY ↗</text>'
 return shell(620,310,p['name'],body)
def leetcode():
 return shell(1280,300,'LeetCode',f'<text x="55" y="55" class="label mono">COMPETITIVE PRACTICE / LEETCODE</text><text x="55" y="145" fill="{TX}" font-size="48" font-weight="900">Bhavesh_Gupta14</text><text x="55" y="195" class="muted" font-size="18">Verified username and profile link · no fabricated solved counts</text><text x="55" y="245" fill="{BU}" font-size="16" class="mono">leetcode.com/u/Bhavesh_Gupta14</text><text x="1100" y="180" text-anchor="middle" fill="{BU}" opacity=".16" font-size="120" font-weight="900">LC</text>')
def links():
 labs=[('GitHub','GH',TX),('LinkedIn','in',SA),('LeetCode','LC',BU),('Email','@',BL)]; out='<text x="48" y="55" class="label mono">FIND ME AROUND THE WEB</text>'
 for i,(lab,g,c) in enumerate(labs):
  x=50+i*300;out+=f'<rect x="{x}" y="100" width="270" height="105" rx="20" fill="#17191D" stroke="{BD}"/><circle cx="{x+48}" cy="151" r="25" fill="{c}" opacity=".15"/><text x="{x+48}" y="158" text-anchor="middle" fill="{c}" font-size="16" font-weight="900">{g}</text><text x="{x+88}" y="157" fill="{TX}" font-size="19" font-weight="800">{lab}</text><rect x="{x+20}" y="197" width="230" height="3" rx="2" fill="{c}" style="animation:pulse 3s infinite"/>'
 return shell(1280,250,'Links',out)
def footer(): return shell(1280,105,'Footer',f'<text x="640" y="64" text-anchor="middle" fill="{TX}" font-size="22" class="mono">Thanks for stopping by — let\'s build something that scales.<tspan fill="{OR}" style="animation:pulse 1s infinite"> █</tspan></text>')
def readme():
 ps=''.join(f'<td width="50%"><a href="{e(p["url"])}"><img src="./profile/cards/project-{i+1}.svg" width="100%" alt="{e(p["name"])}"></a></td>'+('</tr><tr>' if i%2==1 else '') for i,p in enumerate(D['projects']))
 return f'''<div align="center">\n<img src="./profile/cards/header.svg" width="100%" alt="Bhavesh Gupta animated profile header">\n<img src="./profile/cards/about.svg" width="100%" alt="About Bhavesh Gupta">\n<img src="./profile/cards/tech-stack.svg" width="100%" alt="Verified technology orbit">\n</div>\n<table><tr><td width="50%"><img src="./profile/cards/stats.svg" width="100%" alt="GitHub statistics"></td><td width="50%"><img src="./profile/cards/languages.svg" width="100%" alt="Most used languages"></td></tr></table>\n<div align="center"><img src="./profile/cards/streak.svg" width="100%" alt="Contribution streak"><img src="./profile/cards/contribution-tetris.svg" width="100%" alt="Contribution Tetris"><img src="./profile/cards/activity.svg" width="100%" alt="60 day contribution activity"><img src="./profile/cards/trophies.svg" width="100%" alt="Data-supported trophy cabinet"></div>\n<table><tr>{ps}</tr></table>\n<div align="center"><a href="{e(D['leetcode']['url'])}"><img src="./profile/cards/leetcode.svg" width="100%" alt="LeetCode profile"></a><img src="./profile/cards/links.svg" width="100%" alt="Contact links"><p><a href="{e(D['profile']['url'])}">GitHub</a> · <a href="{e(D['links']['linkedin'])}">LinkedIn</a> · <a href="{e(D['leetcode']['url'])}">LeetCode</a> · <a href="mailto:{e(D['links']['email'])}">Email</a></p><img src="./profile/cards/footer.svg" width="100%" alt="Thanks for stopping by"></div>\n'''
def main():
 C.mkdir(parents=True,exist_ok=True); outs={'header.svg':header(),'about.svg':about(),'tech-stack.svg':tech(),'stats.svg':stats(),'languages.svg':languages(),'streak.svg':streak(),'contribution-tetris.svg':tetris(),'activity.svg':activity(),'trophies.svg':trophies(),'leetcode.svg':leetcode(),'links.svg':links(),'footer.svg':footer()}
 for i,p in enumerate(D['projects']): outs[f'project-{i+1}.svg']=project(p,i)
 for n,s in outs.items(): (C/n).write_text(s,encoding='utf8')
 (ROOT/'README.md').write_text(readme(),encoding='utf8'); print('rendered',len(outs),'cards', 'STATIC' if STATIC else 'animated')
if __name__=='__main__':main()

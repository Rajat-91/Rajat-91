"""Daily public activity for Rajat-91. No third-party Python modules."""
import datetime as dt, json,os,urllib.request,html,collections,re
from pathlib import Path
from zoneinfo import ZoneInfo
query="""query {
 user(login:"Rajat-91"){
 followers{totalCount}
 repositories(first:100,privacy:PUBLIC,ownerAffiliations:[OWNER],orderBy:{field:PUSHED_AT,direction:DESC}){
 totalCount nodes{name isFork stargazerCount primaryLanguage{name}
 defaultBranchRef{target{... on Commit{history(first:5){nodes{oid committedDate author{user{login}}}}}}}}
 }
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 }
}"""
def render(u,now):
 today=now.date().isoformat()
 repos=u['repositories']
 rows=[r for r in repos['nodes'] if r['name'].lower()!='rajat-91' and re.fullmatch(r'[A-Za-z0-9_.-]+',r['name'])]
 languages=collections.Counter(r['primaryLanguage']['name'] for r in rows if not r['isFork'] and r['primaryLanguage'])
 commits=[]
 for r in rows:
  ref=r.get('defaultBranchRef') or {}
  for c in (ref.get('target') or {}).get('history',{}).get('nodes',[]):
   if ((c.get('author') or {}).get('user') or {}).get('login','').lower()=='rajat-91' and re.fullmatch('[0-9a-f]{40}',c['oid']):
    commits.append((c['committedDate'][:10],r['name'],c['oid']))
 cal=u['contributionsCollection']['contributionCalendar']
 days=[d for w in cal['weeks'] for d in w['contributionDays'] if d['date']<=today]
 streak=0
 for d in reversed(days):
  if d['contributionCount']:streak+=1
  elif d['date']!=today:break
 colors=['#b69aff','#68ddff','#ff9285','#ffc767','#91b7ff','#5cebc5']
 k=now.toordinal()%6
 col=colors[k]
 focus=['Computer vision','Full-stack development','Security','C++ and DSA','Cloud systems','Document AI'][k]
 greeting='Good morning' if now.hour<12 else ('Good afternoon' if now.hour<17 else 'Good evening')
 svg='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="232"><rect width="1080" height="232" fill="#080a1c"/>'
 svg+=f'<text x="30" y="46" fill="{col}" font-family="monospace" font-size="25">{greeting} from India · Focus of the day / {focus}</text>'
 for i,d in enumerate(days[-91:]):
  count=d['contributionCount']
  y=161-min(90,count*6)
  svg+=f'<rect x="{30+11*i}" y="{y}" width="7" height="{166-y}" rx="3" fill="{col if count else "#343a53"}"/>'
 svg+=f'<text x="30" y="207" fill="#e6e3ff" font-size="19" font-family="monospace">91 days of contributions · Updated {today} IST · Bars capped at 15 per day</text></svg>'
 out=['<img src="assets/r91/activity.svg" width="100%" alt="Last 91 days of GitHub contributions">']
 out.append(f'<p><b>{repos["totalCount"]}</b> public repositories · <b>{u["followers"]["totalCount"]}</b> followers · <b>{cal["totalContributions"]}</b> contributions in the past year · <b>{streak}</b> day streak within that year</p>')
 def link(n,s=''):return f'<a href="https://github.com/Rajat-91/{n}{s}">{n}</a>'
 out.append('<p><b>Recent pushes</b>　'+' · '.join(link(r['name']) for r in rows[:4])+'</p>')
 if languages:out.append('<p><b>Primary languages by public non-fork repo count</b>　'+' · '.join(html.escape(t)+' ('+str(n)+')' for t,n in languages.most_common(5))+'</p>')
 if commits:out.append('<p><b>Recent commits from default branches</b><br>'+'<br>'.join(d+'　'+link(n,'/commit/'+oid)+'　<code>'+oid[:7]+'</code>' for d,n,oid in sorted(commits,reverse=True)[:3])+'</p>')
 return svg,'\n\n'.join(out)
def update(s,body):
 a,b='<!-- R91:BEGIN -->','<!-- R91:END -->'
 before,rest=s.split(a)
 _,after=rest.split(b)
 return before+a+'\n\n'+body+'\n\n'+b+after
if __name__=='__main__':
 req=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':query}).encode(),{'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=40) as response:data=json.load(response)
 if data.get('errors'):raise RuntimeError('GitHub query failed. Existing activity preserved.')
 svg,body=render(data['data']['user'],dt.datetime.now(ZoneInfo('Asia/Kolkata')))
 path=Path('README.md')
 new=update(path.read_text(),body)
 Path('assets/r91/activity.svg').write_text(svg)
 path.write_text(new)

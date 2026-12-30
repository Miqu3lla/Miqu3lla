"""Render original SVG stats using public GitHub GraphQL data, without third-party image services."""
from pathlib import Path
from datetime import datetime, timezone, timedelta, date
from html import escape
import argparse, json, os, urllib.request
from collections import defaultdict
ROOT=Path(__file__).resolve().parent.parent
ASSETS=ROOT/'assets'
INK='#080d19'; PANEL='#101c36'; BORDER='#314b79'; PALE='#dceafd'; BLUE='#8cb7e9'; MUTED='#99b2d2'
COLORS=['#1a2945','#284875','#4776ad','#79a8da','#c4e5ff']
FONT={
'0':['111','101','101','101','111'],'1':['010','110','010','010','111'],
'2':['111','001','111','100','111'],'3':['111','001','111','001','111'],
'4':['101','101','111','001','001'],'5':['111','100','111','001','111'],
'6':['111','100','111','101','111'],'7':['111','001','010','010','010'],
'8':['111','101','111','101','111'],'9':['111','101','111','001','111'],
'-':['000','000','111','000','000'],',':['000','000','000','010','100']}
def r(x,y,w,h,c):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def t(x,y,s,sz=16,c=PALE,anchor='start',bold=False):
    return f'<text x="{x}" y="{y}" font-family="monospace" font-size="{sz}" fill="{c}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}">{escape(str(s))}</text>'
def wrap(w,h,b,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>{b}</svg>'
def frame(w,h):
    return r(0,0,w,h,INK)+r(3,3,w-6,h-6,PANEL)+f'<path d="M18 7 H{w-18}V12H{w-7}V{h-12}H{w-18}V{h-7}H18V{h-12}H7V12H18Z" fill="none" stroke="{BORDER}" stroke-width="2" shape-rendering="crispEdges"/>'
def rune(x,y,c=BLUE):
    return f'<path d="M{x+4} {y}h4v4h4v4h-4v4h-4v-4h-4v-4h4z" fill="{c}" shape-rendering="crispEdges"/>'
def digits(x,y,value,c=PALE):
    label='-' if value is None else f'{value:,}'
    px=min(5, max(2, 160//max(4,len(label)*4)))
    return '<g shape-rendering="crispEdges">'+''.join(r(x+i*4*px+xx*px,y+yy*px,px,px,c) for i,ch in enumerate(label) for yy,row in enumerate(FONT[ch]) for xx,p in enumerate(row) if p=='1')+'</g>'
def graphql(query,variables):
    token=os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if not token:raise RuntimeError('No GitHub API token. Set GH_TOKEN or use --placeholder.')
    req=urllib.request.Request('https://api.github.com/graphql',data=json.dumps({'query':query,'variables':variables}).encode(),headers={'Authorization':f'Bearer {token}','Content-Type':'application/json','User-Agent':'moonlit-archive'})
    with urllib.request.urlopen(req,timeout=45) as res: payload=json.load(res)
    if payload.get('errors'):raise RuntimeError(str(payload['errors']))
    return payload['data']
def fetch(login):
    now=datetime.now(timezone.utc)
    end=now.date(); start=end-timedelta(days=364)
    q="""query($login:String!,$start:DateTime!,$end:DateTime!,$cursor:String){
    user(login:$login){ login followers{totalCount}
      repositories(first:100,privacy:PUBLIC,ownerAffiliations:OWNER,after:$cursor){
      totalCount nodes{stargazerCount} pageInfo{hasNextPage endCursor}}
      contributionsCollection(from:$start,to:$end){
       totalCommitContributions totalIssueContributions totalPullRequestContributions
       contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}
      }
    }}"""
    variables={'login':login,'start':start.isoformat()+'T00:00:00Z','end':now.isoformat().replace('+00:00','Z'),'cursor':None}
    user=graphql(q,variables)['user']
    if not user:raise RuntimeError('GitHub user not found')
    repos=user['repositories']; stars=sum(n['stargazerCount'] for n in repos['nodes'])
    page=repos
    while page['pageInfo']['hasNextPage']:
        variables['cursor']=page['pageInfo']['endCursor']
        page=graphql(q,variables)['user']['repositories']
        stars+=sum(n['stargazerCount'] for n in page['nodes'])
    collection=user['contributionsCollection']
    days={}
    for week in collection['contributionCalendar']['weeks']:
        for d in week['contributionDays']:
            day=date.fromisoformat(d['date'])
            if start<=day<=end:
                days[day]=(d['contributionCount'],d['contributionLevel'])
    if not days:raise RuntimeError('No contribution calendar returned')
    counts=[days.get(start+timedelta(days=i),(0,'NONE'))[0] for i in range(365)]
    best=run=0
    for count in counts:
        run=run+1 if count>0 else 0
        best=max(best,run)
    current=0
    pos=364 if counts[-1]>0 else 363
    while pos>=0 and counts[pos]>0:current+=1;pos-=1
    return {'start':start,'end':end,'days':days,'updated':end.isoformat(),
            'metrics':[sum(counts),collection['totalCommitContributions'],collection['totalPullRequestContributions'],collection['totalIssueContributions'],current,best,repos['totalCount'],stars]}
LABELS=['Contributions','Commits','Pull requests','Issues opened','Current streak','Best streak','Public repos','Repo stars']
def render_stats(data):
    body=frame(960,244)+rune(28,24)+t(50,34,'CHARACTER RECORD',18,PALE,bold=True)+t(930,34,'365-DAY WINDOW' if data else 'AWAITING FIRST SYNC',12,MUTED,'end')
    for i,label in enumerate(LABELS):
        x=28+(i%4)*229;y=50+(i//4)*82
        body+=r(x,y,219,73,'#0b1427')+r(x,y,219,2,BORDER)+rune(x+12,y+13)
        body+=t(x+33,y+24,label,14,MUTED)
        body+=digits(x+16,y+35,data['metrics'][i] if data else None)
        if i in (4,5):body+=t(x+205,y+57,'DAYS',12,BLUE,'end')
    body+=t(28,232,'Calendar-visible activity; public repository totals. UTC. '+('Updated '+data['updated'] if data else 'No values have been generated yet.'),11,MUTED)
    return wrap(960,244,body,'GitHub activity metrics'+ (': '+', '.join(f'{l} {v}' for l,v in zip(LABELS,data['metrics'])) if data else ' — awaiting first sync'))
def render_map(data):
    body=frame(960,315)+rune(28,24)+t(50,34,'CONSTELLATION TRAIL',18,PALE,bold=True)+t(930,34,'LAST 365 DAYS',12,MUTED,'end')
    x0=80;y0=73;step=15
    if data:
        start,end,days=data['start'],data['end'],data['days']
        base=start-timedelta(days=(start.weekday()+1)%7)
        levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
        last_month=None
        for i in range(365):
            day=start+timedelta(days=i); offset=(day-base).days; col,row=divmod(offset,7)
            count,level=days.get(day,(0,'NONE'))
            xx=x0+step*col;yy=y0+step*row
            if day.month!=last_month and (col==0 or day.day<=7):
                body+=t(xx,64,day.strftime('%b'),11,MUTED);last_month=day.month
            body+=f'<g><title>{day.isoformat()}: {count} contributions</title>'+r(xx,yy,12,12,COLORS[levels.get(level,0)])+'</g>'
        for row,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]:body+=t(70,y0+row*step+10,label,11,MUTED,'end')
        body+=t(80,193,'Less',11,MUTED)
        for i,c in enumerate(COLORS):body+=r(115+i*15,183,12,12,c)
        body+=t(197,193,'More',11,MUTED)
        body+=t(930,193,f'{start.isoformat()} — {end.isoformat()}',11,MUTED,'end')
        counts=[days.get(end-timedelta(days=29-i),(0,'NONE'))[0] for i in range(30)]
        body+=t(29,218,'RECENT ACTIVITY  /  30 DAYS',13,BLUE,bold=True)
        scale=max(1,max(counts)); by=283
        for i,c in enumerate(counts):
            x=80+i*27;h=round(c/scale*49)
            body+=r(x,by-49,20,49,'#12213a')
            if h:body+=r(x,by-h,20,h,'#72a6dc')
        body+=t(80,301,(end-timedelta(days=29)).strftime('%b %d'),11,MUTED)+t(883,301,end.strftime('%b %d'),11,MUTED,'end')
    else:
        body+=r(28,49,904,235,'#0b1427')
        # Decorative stars only; no fake heatmap.
        for x,y in [(112,76),(211,240),(356,106),(515,76),(648,233),(826,92),(874,218)]:
            body+=rune(x,y,'#324f79')
        body+=t(480,140,'The stars are waiting.',24,PALE,'middle',True)+t(480,173,'Run the refresh workflow to reveal real activity.',14,MUTED,'middle')
    return wrap(960,315,body,'GitHub contributions calendar and 30-day activity graph' if data else 'Awaiting real contribution data')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--username',default='miqu3lla')
    parser.add_argument('--placeholder',action='store_true')
    args=parser.parse_args()
    data=None if args.placeholder else fetch(args.username)
    # Render both before writing, so failed data acquisition never overwrites a good snapshot.
    outputs={'github-stats.svg':render_stats(data),'contribution-map.svg':render_map(data)}
    for name,content in outputs.items():
        (ASSETS/name).write_text(content,encoding='utf-8')

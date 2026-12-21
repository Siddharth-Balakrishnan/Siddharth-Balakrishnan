"""Generate public profile SVGs from GitHub REST and GraphQL data.

Live output only: no fixture mode writes to assets/generated.
"""
from __future__ import annotations
import argparse, datetime as dt, hashlib, html, json, os, re, subprocess, sys, tempfile, urllib.error, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'/'generated'
LOGIN='Siddharth-Balakrishnan'
BG='#080F0B'; SURFACE='#111B15'; BORDER='#315D40'; GREEN='#70EF9B'; AMBER='#ECC45D'; TEXT='#E9E5D9'; MUTED='#84998A'
LEVELS=['#19281D','#285B3A','#357D4B','#51B96F','#70EF9B']

class DataError(Exception): pass

def request_json(url, token, payload=None):
    headers={'Accept':'application/vnd.github+json','User-Agent':'siddharth-dev-console','Authorization':'Bearer '+token}
    if payload is not None: headers['Content-Type']='application/json'
    req=urllib.request.Request(url,data=json.dumps(payload).encode() if payload is not None else None,headers=headers)
    try:
        with urllib.request.urlopen(req,timeout=25) as res:
            data=json.load(res)
            return data, res.headers
    except urllib.error.HTTPError as e:
        remaining=e.headers.get('X-RateLimit-Remaining')
        reason='rate limit' if e.code in (403,429) and remaining=='0' else f'HTTP {e.code}'
        raise DataError(f'GitHub API {reason} at {urllib.parse.urlparse(url).path}') from None
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        raise DataError(f'GitHub API request or JSON failed at {urllib.parse.urlparse(url).path}: {type(e).__name__}') from None

def nonnegative(value, label):
    if type(value) is not int or value<0: raise DataError(f'invalid {label}')
    return value

def fetch_repos(token, request=request_json):
    repos=[]; page=1; seen=set()
    while True:
        if page>100: raise DataError('repository pagination exceeded limit')
        url=f'https://api.github.com/users/{LOGIN}/repos?type=owner&per_page=100&page={page}'
        data,_=request(url,token)
        if not isinstance(data,list): raise DataError('invalid repository page')
        for item in data:
            if not isinstance(item,dict) or not isinstance(item.get('full_name'),str) or type(item.get('fork')) is not bool or type(item.get('private')) is not bool: raise DataError('invalid repository entry')
            name=item['full_name'];stars=nonnegative(item.get('stargazers_count'),'stars')
            if name in seen or not name.lower().startswith(LOGIN.lower()+'/') or item['private']:raise DataError('unexpected repository entry')
            seen.add(name);repos.append((name,item['fork'],stars))
        if len(data)<100:break
        page+=1
    return repos

def period(now):
    today=now.astimezone(dt.timezone.utc).date()
    first=today-dt.timedelta(days=364)
    return first,today

QUERY='''query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){login contributionsCollection(from:$from,to:$to){totalPullRequestContributions contributionCalendar{totalContributions weeks{firstDay contributionDays{date contributionCount weekday}}}}}}'''

def parse_calendar(data,first,last):
    try:
        if data.get('errors'):raise DataError('GitHub GraphQL returned errors')
        user=data['data']['user'];collection=user['contributionsCollection'];calendar=collection['contributionCalendar']
        if user['login'].lower()!=LOGIN.lower():raise DataError('wrong GraphQL user')
        pr=nonnegative(collection['totalPullRequestContributions'],'PR count')
        cal_total=nonnegative(calendar['totalContributions'],'calendar total')
        weeks=calendar['weeks']
        if not isinstance(weeks,list):raise DataError('invalid weeks')
        by_date={}
        for week in weeks:
            if not isinstance(week,dict) or not isinstance(week.get('contributionDays'),list):raise DataError('invalid week')
            for day in week['contributionDays']:
                date=dt.date.fromisoformat(day['date']);count=nonnegative(day['contributionCount'],'daily count')
                if date in by_date:raise DataError('duplicate calendar date')
                by_date[date]=count
        expected=[first+dt.timedelta(days=i) for i in range((last-first).days+1)]
        if any(d not in by_date for d in expected):raise DataError('missing calendar dates')
        days=[(d,by_date[d]) for d in expected]
        if sum(n for _,n in days)!=cal_total:raise DataError('calendar total does not match daily sum')
        return days,pr
    except (KeyError,TypeError,ValueError,AttributeError) as e:raise DataError('invalid GraphQL calendar response') from None

def streaks(days):
    runs=[];run=0
    for _,count in days:
        if count:run+=1
        elif run:runs.append(run);run=0
    if run:runs.append(run)
    longest=max(runs,default=0)
    # A zero today leaves yesterday's streak current until the day is over.
    current=0
    i=len(days)-1
    if i>=0 and days[i][1]==0:i-=1
    while i>=0 and days[i][1]>0:current+=1;i-=1
    return current,longest

def esc(s):return html.escape(str(s),quote=True)
def base(w,h,body):
    style=f'''<style><![CDATA[text{{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;fill:{TEXT}}}.prompt{{fill:{GREEN};font-weight:700}}.muted{{fill:{MUTED}}}.amber{{fill:{AMBER}}}.led{{animation:led 4s ease-in-out infinite}}@keyframes led{{50%{{opacity:.65}}}}@media(prefers-reduced-motion:reduce){{.led{{animation:none!important}}}}]]></style>'''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img">{style}<rect width="{w}" height="{h}" fill="{BG}"/><rect x="2" y="2" width="{w-4}" height="{h-4}" rx="12" fill="none" stroke="{GREEN}" stroke-width="2"/>{body}</svg>\n'
def text(x,y,s,size=18,cls=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}">{esc(s)}</text>'

def stats_svg(metrics,first,last,sync):
    w=500;h=427
    b=text(25,39,'$ gh stats --user siddharth',22,'prompt')
    b+=text(25,62,f'Activity: {first} to {last} UTC',13,'muted')
    b+=text(25,79,'Profile metrics: sync snapshot',13,'muted')
    rows=[('PUBLIC REPOS',metrics['public_repos']),('FOLLOWERS',metrics['followers']),('OWNED STARS',metrics['stars']),('CONTRIBUTIONS',metrics['contributions']),('PULL REQUESTS',metrics['pull_requests']),('ACTIVE DAYS',metrics['active_days']),('CURRENT STREAK',metrics['current_streak']),('LONGEST STREAK',metrics['longest_streak'])]
    for i,(label,value) in enumerate(rows):
        x=25;y=110+i*36
        b+=f'<rect x="{x}" y="{y-22}" width="450" height="32" fill="{SURFACE}" stroke="{BORDER}"/>'
        b+=text(x+12,y,label,15,'muted')
        b+=f'<text x="{x+435}" y="{y}" text-anchor="end" font-size="21" class="{"amber" if value is None else "prompt"}">{esc(str(value) if value is not None else "N/A")}</text>'
    b+=text(25,410,'Last published sync: '+sync.strftime('%Y-%m-%d %H:%M UTC'),13,'muted')
    return base(w,h,b)

def rack_svg(days,first,last,sync):
    # Sunday-start calendar weeks; real days only, no fabricated padding units.
    groups=[]
    for date,count in days:
        sunday=date-dt.timedelta(days=(date.weekday()+1)%7)
        if not groups or groups[-1][0]!=sunday:groups.append((sunday,[]))
        groups[-1][1].append((date,count))
    if not 52<=len(groups)<=54:raise DataError('unexpected rack count')
    w=610;h=565;b=text(24,40,'$ htop --contributions --365d',25,'prompt')
    b+=text(25,65,f'{first} to {last} UTC · {sum(n for _,n in days)} contributions · {sum(n>0 for _,n in days)} active days',12,'muted')+f'<circle cx="576" cy="36" r="4" fill="{AMBER}" class="led"><title>Decorative console activity light</title></circle>'
    # Four rows of up to 14 racks keep day units legible on narrow screens.
    for idx,(sunday,items) in enumerate(groups):
        bank=idx//14;col=idx%14;x=27+col*39;y=89+bank*99
        b+=f'<rect x="{x}" y="{y}" width="32" height="83" rx="2" fill="{SURFACE}" stroke="{BORDER}"/>'
        for date,count in items:
            weekday=(date.weekday()+1)%7;yy=y+5+weekday*10
            level=0 if count==0 else 1 if count==1 else 2 if count<=3 else 3 if count<=6 else 4
            b+=f'<g><title>{date.isoformat()}: {count} contribution{"s" if count!=1 else ""}</title><rect x="{x+4}" y="{yy}" width="24" height="7" rx="1" fill="#233329" stroke="{BORDER}" stroke-width=".5"/><rect x="{x+20}" y="{yy+2}" width="5" height="3" fill="{LEVELS[level]}"/></g>'
        if idx==0 or items[0][0].day<=7:
            b+=text(x,y-4,items[0][0].strftime('%b'),10,'amber')
    b+=text(25,497,'ACTIVITY / unit LED',14,'muted')
    for i,label in enumerate(['Idle','Low','Moderate','High','Very high']):
        x=24+i*115
        b+=f'<rect x="{x}" y="508" width="13" height="10" fill="{LEVELS[i]}" stroke="{BORDER}"/>'+text(x+19,518,label,11)
    b+=text(25,542,'One rack = Sunday–Saturday; one occupied unit = one actual day.',11,'muted')+text(25,556,'LED colour encodes count. Any pulse is decorative.',11,'muted')
    return base(w,h,b)

def token_from_environment():
    token=os.environ.get('GH_READ_TOKEN') or os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    if token:return token
    if os.environ.get('PROFILE_USE_GH_AUTH')=='1':
        result=subprocess.run(['gh','auth','token'],capture_output=True,text=True,check=False)
        if result.returncode==0:return result.stdout.strip()
    raise DataError('missing API credentials: set GH_READ_TOKEN, or PROFILE_USE_GH_AUTH=1 for local gh login')

def collect(token,now,request=request_json):
    first,last=period(now)
    profile,_=request(f'https://api.github.com/users/{LOGIN}',token)
    if not isinstance(profile,dict) or profile.get('login','').lower()!=LOGIN.lower():raise DataError('invalid REST profile')
    public=nonnegative(profile.get('public_repos'),'public repositories')
    followers=nonnegative(profile.get('followers'),'followers')
    repos=fetch_repos(token,request)
    if public!=len(repos):raise DataError('repository count does not match paginated list')
    stars=sum(n for _,fork,n in repos if not fork)
    from_ts=first.isoformat()+'T00:00:00Z'
    to_ts=now.astimezone(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
    payload={'query':QUERY,'variables':{'login':LOGIN,'from':from_ts,'to':to_ts}}
    graphql,_=request('https://api.github.com/graphql',token,payload)
    days,pr=parse_calendar(graphql,first,last)
    current,longest=streaks(days)
    metrics={'public_repos':public,'followers':followers,'stars':stars,'contributions':sum(n for _,n in days),'pull_requests':pr,'active_days':sum(n>0 for _,n in days),'current_streak':current,'longest_streak':longest}
    return metrics,days,first,last

def publish(files,out=OUT):
    # Validate all output before touching existing assets. Stage in the same directory.
    if set(files)!={'stats.svg','contribution-rack.svg'}:raise DataError('invalid output set')
    for name,data in files.items():
        try:ET.fromstring(data)
        except ET.ParseError:raise DataError('generated SVG is invalid') from None
    out.mkdir(parents=True,exist_ok=True)
    old={name:(out/name).read_bytes() if (out/name).exists() else None for name in files}
    staged={}
    try:
        for name,data in files.items():
            with tempfile.NamedTemporaryFile(dir=out,prefix='.staged-',delete=False) as f:
                f.write(data.encode());staged[name]=Path(f.name)
        for name,path in staged.items():os.replace(path,out/name)
    except Exception:
        for name,raw in old.items():
            if raw is None:(out/name).unlink(missing_ok=True)
            else:(out/name).write_bytes(raw)
        raise
    finally:
        for path in staged.values():path.unlink(missing_ok=True)

def snapshot_digest(metrics,days,first,last):
    payload={'metrics':metrics,'days':[(d.isoformat(),n) for d,n in days],'first':first.isoformat(),'last':last.isoformat()}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def tagged(svg,digest):
    return svg.replace('<svg ',f'<!-- profile-data-sha256:{digest} -->\n<svg ',1)

def existing_digest(path):
    if not path.is_file():return None
    match=re.search(r'profile-data-sha256:([0-9a-f]{64})',path.read_text())
    return match.group(1) if match else None

def refresh(token,now,out=OUT,request=request_json):
    metrics,days,first,last=collect(token,now,request)
    digest=snapshot_digest(metrics,days,first,last)
    if all(existing_digest(out/name)==digest for name in ('stats.svg','contribution-rack.svg')):
        return False,first,last
    files={'stats.svg':tagged(stats_svg(metrics,first,last,now),digest),
           'contribution-rack.svg':tagged(rack_svg(days,first,last,now),digest)}
    publish(files,out)
    return True,first,last

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true',required=True,help='fetch real GitHub API data')
    parser.parse_args()
    try:
        changed,first,last=refresh(token_from_environment(),dt.datetime.now(dt.timezone.utc))
        action='updated' if changed else 'unchanged'
        print(f'Success: validated live data for {first} through {last}; generated assets {action}.')
    except DataError as e:
        print(f'Refresh failed: {e}; existing assets preserved.',file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())

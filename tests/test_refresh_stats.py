import datetime as dt
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import refresh_stats as m

UTC=dt.timezone.utc
NOW=dt.datetime(2024,3,1,12,tzinfo=UTC)

def graph(first,last,counts=None):
    counts=counts or {}
    days=[];date=first
    while date<=last:
        days.append({'date':date.isoformat(),'contributionCount':counts.get(date,0),'weekday':(date.weekday()+1)%7})
        date+=dt.timedelta(days=1)
    weeks=[]
    for i in range(0,len(days),7):weeks.append({'firstDay':days[i]['date'],'contributionDays':days[i:i+7]})
    return {'data':{'user':{'login':m.LOGIN,'contributionsCollection':{'totalPullRequestContributions':2,'contributionCalendar':{'totalContributions':sum(x['contributionCount'] for x in days),'weeks':weeks}}}}}

class PipelineTests(unittest.TestCase):
    def test_leap_boundary(self):
        first,last=m.period(NOW)
        self.assertEqual(last,dt.date(2024,3,1))
        self.assertEqual((last-first).days,364)
        self.assertIn(dt.date(2024,2,29),[first+dt.timedelta(days=i) for i in range(365)])
    def test_calendar_and_partial_weeks(self):
        first,last=m.period(NOW);g=graph(first,last,{last:3})
        days,pr=m.parse_calendar(g,first,last)
        self.assertEqual((len(days),pr,days[-1][1]),(365,2,3))
        svg=m.rack_svg(days,first,last,NOW)
        self.assertEqual(svg.count('<g><title>'),365)
        self.assertIn(f'{last}: 3 contributions',svg)
    def test_empty_calendar_rejected(self):
        first,last=m.period(NOW);g=graph(first,last)
        g['data']['user']['contributionsCollection']['contributionCalendar']['weeks']=[]
        with self.assertRaises(m.DataError):m.parse_calendar(g,first,last)
    def test_invalid_api_response(self):
        first,last=m.period(NOW);g=graph(first,last)
        g['data']['user']['contributionsCollection']['contributionCalendar']['weeks'][0]['contributionDays'][0]['contributionCount']='3'
        with self.assertRaises(m.DataError):m.parse_calendar(g,first,last)
    def test_streaks(self):
        first=dt.date(2024,1,1)
        days=[(first+dt.timedelta(days=i),n) for i,n in enumerate([1,1,0,2,2,2,0,0])]
        self.assertEqual(m.streaks(days),(0,3))
        days[-1]=(days[-1][0],1)
        self.assertEqual(m.streaks(days),(1,3))
        days[-2]=(days[-2][0],1)
        self.assertEqual(m.streaks(days),(5,5))
    def test_pagination_and_fork_exclusion(self):
        def req(url,token,payload=None):
            if url.endswith('page=1'):return ([{'full_name':f'{m.LOGIN}/r{i}','fork':i==0,'private':False,'stargazers_count':i} for i in range(100)],{})
            return ([{'full_name':f'{m.LOGIN}/last','fork':False,'private':False,'stargazers_count':5}],{})
        repos=m.fetch_repos('x',req)
        self.assertEqual(len(repos),101)
        self.assertEqual(sum(n for _,fork,n in repos if not fork),sum(range(1,100))+5)
    def test_collect_response_parsing(self):
        first,last=m.period(NOW)
        def req(url,token,payload=None):
            if '/graphql' in url:return graph(first,last,{last:1}),{}
            if '/repos?' in url:return [{'full_name':m.LOGIN+'/a','fork':False,'private':False,'stargazers_count':7}],{}
            return {'login':m.LOGIN,'public_repos':1,'followers':4},{}
        metrics,days,_,_=m.collect('x',NOW,req)
        self.assertEqual((metrics['stars'],metrics['followers'],metrics['active_days'],metrics['current_streak']),(7,4,1,1))
    def test_missing_credentials(self):
        with patch.dict(os.environ,{},clear=True):
            with self.assertRaises(m.DataError):m.token_from_environment()
    def test_api_rate_limit(self):
        from urllib.error import HTTPError
        from email.message import Message
        h=Message();h['X-RateLimit-Remaining']='0'
        with patch('urllib.request.urlopen',side_effect=HTTPError('https://api.github.com/graphql',403,'forbidden',h,None)):
            with self.assertRaisesRegex(m.DataError,'rate limit'):m.request_json('https://api.github.com/graphql','x',{})
    def test_auth_failure(self):
        from urllib.error import HTTPError
        from email.message import Message
        with patch('urllib.request.urlopen',side_effect=HTTPError('https://api.github.com/graphql',401,'unauthorized',Message(),None)):
            with self.assertRaisesRegex(m.DataError,'HTTP 401'):m.request_json('https://api.github.com/graphql','x',{})
    def test_svg_determinism_and_validity(self):
        import xml.etree.ElementTree as ET
        first,last=m.period(NOW);days,_=m.parse_calendar(graph(first,last),first,last)
        a=m.rack_svg(days,first,last,NOW)
        self.assertEqual(a,m.rack_svg(days,first,last,NOW))
        ET.fromstring(a)
        ET.fromstring(m.stats_svg({k:0 for k in ['public_repos','followers','stars','contributions','pull_requests','active_days','current_streak','longest_streak']},first,last,NOW))
    def test_refresh_no_change_keeps_timestamp_and_bytes(self):
        first,last=m.period(NOW)
        def req(url,token,payload=None):
            if '/graphql' in url:return graph(first,last,{last:1}),{}
            if '/repos?' in url:return [{'full_name':m.LOGIN+'/a','fork':False,'private':False,'stargazers_count':7}],{}
            return {'login':m.LOGIN,'public_repos':1,'followers':4},{}
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            changed,_,_=m.refresh('x',NOW,out,req)
            self.assertTrue(changed)
            before={p.name:p.read_bytes() for p in out.iterdir()}
            changed,_,_=m.refresh('x',NOW+dt.timedelta(minutes=1),out,req)
            self.assertFalse(changed)
            self.assertEqual(before,{p.name:p.read_bytes() for p in out.iterdir()})

    def test_refresh_failure_keeps_both_assets(self):
        first,last=m.period(NOW)
        def good(url,token,payload=None):
            if '/graphql' in url:return graph(first,last),{}
            if '/repos?' in url:return [{'full_name':m.LOGIN+'/a','fork':False,'private':False,'stargazers_count':7}],{}
            return {'login':m.LOGIN,'public_repos':1,'followers':4},{}
        with tempfile.TemporaryDirectory() as d:
            out=Path(d);m.refresh('x',NOW,out,good)
            before={p.name:p.read_bytes() for p in out.iterdir()}
            def bad(url,token,payload=None):raise m.DataError('rate limit')
            with self.assertRaises(m.DataError):m.refresh('x',NOW+dt.timedelta(hours=6),out,bad)
            self.assertEqual(before,{p.name:p.read_bytes() for p in out.iterdir()})

    def test_publish_allowlist(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(m.DataError):m.publish({'README.md':'<svg/>'},Path(d))

    def test_failed_generation_preserves_assets(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d);(out/'stats.svg').write_text('<svg/>')
            with self.assertRaises(m.DataError):m.publish({'stats.svg':'<svg>','contribution-rack.svg':'<svg/>'},out)
            self.assertEqual((out/'stats.svg').read_text(),'<svg/>')
            self.assertFalse((out/'contribution-rack.svg').exists())

if __name__=='__main__':unittest.main()

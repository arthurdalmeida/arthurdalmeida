"""Update the contribution card using the authenticated GitHub GraphQL API."""
import datetime as dt
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen

end = dt.datetime.now(dt.timezone.utc)
start = end - dt.timedelta(days=364)
query = '''query($login:String!, $from:DateTime!, $to:DateTime!) {
  user(login:$login) { contributionsCollection(from:$from,to:$to) {
    contributionCalendar { totalContributions }
  } }
}'''
variables = {'login': os.environ.get('PROFILE_LOGIN','arthurdalmeida'), 'from': start.replace(hour=0,minute=0,second=0,microsecond=0).isoformat(), 'to': end.isoformat()}
request = Request('https://api.github.com/graphql', data=json.dumps({'query':query,'variables':variables}).encode(), headers={'Authorization':'Bearer '+os.environ['GH_TOKEN'],'Content-Type':'application/json','User-Agent':'profile-contribution-counter'})
with urlopen(request, timeout=30) as response:
    data = json.load(response)
if data.get('errors'):
    raise RuntimeError(str(data['errors']))
count = data['data']['user']['contributionsCollection']['contributionCalendar']['totalContributions']
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="840" height="115" viewBox="0 0 840 115" role="img" aria-label="{count} contributions in the last 12 months"><rect x="1" y="1" width="838" height="113" rx="12" fill="#101010" stroke="#333333"/><g font-family="monospace" text-anchor="middle"><text x="420" y="49" font-weight="bold" font-size="34" fill="#f5f5f5">{count:,}</text><text x="420" y="76" font-size="14" fill="#d4d4d4">Total contributions</text><text x="420" y="96" font-size="11" fill="#a3a3a3">Last 12 months · visible to API token</text></g></svg>'''
(Path(__file__).resolve().parents[1]/'assets'/'contributions.svg').write_text(svg+'\n')

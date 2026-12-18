"""Read-only external verification; never imputes quotes or changes the input CSV."""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from urllib.request import urlopen

ALIASES = dict(zip(
    ['AC Milan','AC Monza','ACF Fiorentina','AS Roma','Atalanta BC','Bologna FC 1909','Cagliari Calcio','Como 1907','Empoli FC','FC Internazionale Milano','Frosinone Calcio','Genoa CFC','Hellas Verona FC','Juventus FC','Parma Calcio 1913','SS Lazio','SSC Napoli','Spezia Calcio','Torino FC','UC Sampdoria','US Cremonese','US Lecce','US Salernitana 1919','US Sassuolo Calcio','Udinese Calcio','Venezia FC'],
    ['Milan','Monza','Fiorentina','Roma','Atalanta','Bologna','Cagliari','Como','Empoli','Inter','Frosinone','Genoa','Verona','Juventus','Parma','Lazio','Napoli','Spezia','Torino','Sampdoria','Cremonese','Lecce','Salernitana','Sassuolo','Udinese','Venezia']))

def key(r):
    return tuple(r[c] for c in ('Date','HomeTeam','AwayTeam'))

def index(rows):
    counts = Counter(map(key, rows))
    return {key(r): r for r in rows}, [list(k) for k,n in counts.items() if n > 1]

def compare(local, external, fields):
    lookup, duplicates = index(external)
    local_index, local_duplicates = index(local)
    result = dict(local_rows=len(local), source_rows=len(external), matched_results=0,
                  matched_complete_odds=0, differences=[], missing_matches=[], missing_values=[],
                  extra_matches=[list(k) for k in lookup if k not in local_index],
                  source_duplicates=duplicates, local_duplicates=local_duplicates)
    for r in local:
        k = key(r)
        if k not in lookup:
            result['missing_matches'].append(list(k))
            continue
        s = lookup[k]
        if all(r[c] and s[c] and Decimal(r[c]) == Decimal(s[c]) for c in ('FTHG','FTAG')):
            result['matched_results'] += 1
        if 'B365H' in fields and all(r[c] and s[c] and Decimal(r[c]) == Decimal(s[c]) for c in ('B365H','B365D','B365A')):
            result['matched_complete_odds'] += 1
        for c in fields:
            a,b = r[c],s[c]
            entry = dict(match=list(k),field=c,local=a,source=b)
            if not a or not b:
                result['missing_values'].append(entry)
            elif Decimal(a) != Decimal(b):
                result['differences'].append(entry)
    return result

def audit(input_path, cache, download=False):
    raw = input_path.read_bytes()
    local = list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    if not local:
        raise ValueError('Input CSV contains no matches')
    seasons = sorted({int(r['Date'][:4]) - (int(r['Date'][5:7]) < 7) for r in local})
    fd, of, sources, errors = [], [], [], []
    cache.mkdir(parents=True, exist_ok=True)
    for y in seasons:
        urls = [('fd',f'https://www.football-data.co.uk/mmz4281/{y%100:02}{(y+1)%100:02}/I1.csv','csv'),
                ('of',f'https://raw.githubusercontent.com/openfootball/football.json/master/{y}-{(y+1)%100:02}/it.1.json','json')]
        for provider,url,ext in urls:
            path = cache / f'{provider}_{y}.{ext}'
            try:
                if download:
                    with urlopen(url, timeout=45) as response:
                        data = response.read()
                    path.write_bytes(data)
                data = path.read_bytes()
                sources.append(dict(url=url,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),mode='download' if download else 'cached'))
                if provider == 'fd':
                    for row in csv.DictReader(io.StringIO(data.decode('utf-8-sig'))):
                        if not row.get('Date'): continue
                        row['Date'] = datetime.strptime(row['Date'],'%d/%m/%Y').date().isoformat()
                        fd.append(row)
                else:
                    for row in json.loads(data)['matches']:
                        score = row.get('score',{}).get('ft', ['', ''])
                        of.append(dict(Date=row['date'],HomeTeam=ALIASES[row['team1']],AwayTeam=ALIASES[row['team2']],FTHG=str(score[0]),FTAG=str(score[1])))
            except (OSError,ValueError,KeyError,IndexError) as exc:
                errors.append(dict(url=url,error=str(exc)))
    return dict(checked_at_utc=datetime.now(timezone.utc).isoformat(),input_sha256=hashlib.sha256(raw).hexdigest(),
                sources=sources,errors=errors,football_data=compare(local,fd,['FTHG','FTAG','B365H','B365D','B365A']),
                openfootball=compare(local,of,['FTHG','FTAG']),
                limitations=['Agreement with external archives is not proof of independent upstream sourcing.',
                             'B365H/D/A are pre-closing according to Football-Data notes; exact observation timestamps remain unavailable.',
                             'Missing quotes are not imputed. No input data or model parameters are changed.'])

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path,default=Path('storico_serie_a.csv'))
    parser.add_argument('--cache',type=Path,default=Path('.external-cache'))
    parser.add_argument('--download',action='store_true')
    parser.add_argument('--output',type=Path,default=Path('reports/external_audit.json'))
    args = parser.parse_args()
    report = audit(args.input,args.cache,args.download)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('sources','limitations')},indent=2))
    failures = report['errors'] or any(report[s][k] for s in ('football_data','openfootball') for k in ('differences','missing_matches','extra_matches','source_duplicates','local_duplicates','missing_values'))
    raise SystemExit(1 if failures else 0)

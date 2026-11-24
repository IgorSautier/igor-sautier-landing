"""Export the nevios.fr Umami statistics to CSV files for the KPI dashboard.

Reads the Umami share link from UMAMI_SHARE_URL in .env (never committed), asks Umami
for the last 90 days, and writes the CSV files to .kpi/ (ignored by git).
Usage: python scripts/kpi-umami.py
"""
import csv
import json
import os
import re
import time
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, '.kpi')
API = 'https://cloud.umami.is/analytics/eu/api'
DAY_MS = 86400000


def share_id():
    with open(os.path.join(ROOT, '.env'), encoding='utf-8') as f:
        for line in f:
            m = re.match(r'\s*UMAMI_SHARE_URL\s*=\s*\S*/share/([^/?#\s]+)', line)
            if m:
                return m.group(1)
    raise SystemExit('UMAMI_SHARE_URL is missing from .env')


def get(path, headers=None):
    req = urllib.request.Request(API + path, headers={'Accept': 'application/json', 'User-Agent': 'kpi-export', **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def write(name, columns, rows):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)
    print(f'{name}: {len(rows)} rows')


def main():
    os.makedirs(OUT, exist_ok=True)
    share = get('/share/' + share_id())
    site, auth = share['websiteId'], {'x-umami-share-token': share['token'], 'x-umami-share-context': '1'}
    end = int(time.time() * 1000)
    q90 = f'startAt={end - 90 * DAY_MS}&endAt={end}'
    q28 = f'startAt={end - 28 * DAY_MS}&endAt={end}'
    site_get = lambda p: get(f'/websites/{site}/{p}', auth)

    # One row of headline numbers: last 28 days, the 28 days before, and the 90 days
    s28, s90 = site_get('stats?' + q28), site_get('stats?' + q90)
    prev = s28.get('comparison') or {}
    events28 = {e['x']: e['y'] for e in site_get('metrics?type=event&' + q28)}
    events90 = {e['x']: e['y'] for e in site_get('metrics?type=event&' + q90)}
    write('umami-resume.csv',
          ['visiteurs_28j', 'visiteurs_28j_avant', 'visites_28j', 'pages_vues_28j', 'pages_vues_28j_avant', 'rebonds_28j',
           'clics_audit_28j', 'inscriptions_28j', 'visiteurs_90j', 'visites_90j', 'clics_audit_90j', 'inscriptions_90j', 'exporte_le'],
          [[s28['visitors'], prev.get('visitors'), s28['visits'], s28['pageviews'], prev.get('pageviews'), s28['bounces'],
            events28.get('Clic reserver audit', 0), events28.get('Inscription newsletter', 0),
            s90['visitors'], s90['visits'], events90.get('Clic reserver audit', 0), events90.get('Inscription newsletter', 0),
            datetime.now(timezone.utc).isoformat(timespec='seconds')]])

    # Views and visits per day
    series = site_get(f'pageviews?{q90}&unit=day&timezone=Europe/Paris')
    visits = {p['x'][:10]: p['y'] for p in series.get('sessions', [])}
    write('umami-jours.csv', ['date', 'pages_vues', 'visites'],
          [[p['x'][:10], p['y'], visits.get(p['x'][:10], 0)] for p in series.get('pageviews', [])])

    # Where visitors come from, over 90 days
    write('umami-canaux.csv', ['canal', 'visites'], [[c['x'], c['y']] for c in site_get('metrics?type=channel&' + q90)])
    write('umami-sources.csv', ['source', 'visites'], [[c['x'] or '(direct)', c['y']] for c in site_get('metrics?type=referrer&' + q90)])
    pages = [[p['x'], p['y']] for p in site_get('metrics?type=path&' + q90) if str(p['x']).startswith('/')]
    write('umami-pages.csv', ['page', 'pages_vues'], pages)
    write('umami-evenements.csv', ['evenement', 'total'], [[k, v] for k, v in events90.items()])

    with open(os.path.join(OUT, 'umami-export.json'), 'w', encoding='utf-8') as f:
        json.dump({'at': datetime.now(timezone.utc).isoformat(timespec='seconds')}, f)


if __name__ == '__main__':
    main()

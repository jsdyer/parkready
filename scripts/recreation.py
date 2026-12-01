"""Publish BC Recreation Polygons' project identifiers and defined campsite counts."""
from collections import defaultdict
from datetime import date, datetime, timezone
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT/'data/recreation.json'
SOURCE = 'https://catalogue.data.gov.bc.ca/dataset/recreation-polygons'
OFFICIAL = 'https://www.sitesandtrailsbc.ca/resource/'
SLUG = 'bc-recreation-campsites'


def snapshot(data, checked):
    features = data['features']
    if not features or len(features) != data['numberMatched'] or len(features) != data['numberReturned']:
        raise ValueError('Incomplete Recreation Polygons response')
    records = {}
    for feature in features:
        p = feature['properties']
        ident, name, district, sites = (p[k] for k in ('FOREST_FILE_ID','PROJECT_NAME','GEOGRAPHIC_DISTRICT_NAME','DEFINED_CAMPSITES'))
        if not re.fullmatch(r'REC\d+',ident) or not name or not district or not isinstance(sites,int) or sites <= 0:
            raise ValueError('Invalid recreation site row')
        row = [name, district, sites]
        if ident in records and records[ident] != row:
            raise ValueError(f'Conflicting project records for {ident}')
        records[ident] = row
    return {'checked':checked,'sites':sorted(([ident,*row] for ident,row in records.items()),key=lambda r:(r[2],r[1].casefold(),r[0]))}


def refresh(force=False):
    today = datetime.now(timezone.utc).date()
    if PATH.exists() and not force:
        last = date.fromisoformat(json.loads(PATH.read_text())['checked'])
        if (today-last).days < 7:
            return
    fields = 'FOREST_FILE_ID,PROJECT_NAME,GEOGRAPHIC_DISTRICT_NAME,DEFINED_CAMPSITES'
    params = {'service':'WFS','version':'2.0.0','request':'GetFeature',
              'typeNames':'pub:WHSE_FOREST_TENURE.FTEN_RECREATION_POLY_SVW','outputFormat':'json','count':10000,
              'propertyName':fields,'cql_filter':"LIFE_CYCLE_STATUS_CODE='ACTIVE' AND PROJECT_TYPE ILIKE 'Recreation site' AND DEFINED_CAMPSITES > 0"}
    with urlopen('https://openmaps.gov.bc.ca/geo/pub/ows?'+urlencode(params), timeout=100) as response:
        data = snapshot(json.load(response),today.isoformat())
    temporary = PATH.with_suffix('.tmp')
    temporary.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    temporary.replace(PATH)


def content(data):
    districts = defaultdict(list)
    for ident, name, district, count in data['sites']:
        districts[district].append((ident,name,count))
    title = 'BC recreation sites with defined campsites'
    description = f'Browse {len(data["sites"]):,} recreation sites by district, site name and recorded campsite count. Follow each site to the official visitor listing.'
    body = [f'<h1>{title}</h1><p class="lead">{description}</p><p>These are designated recreation sites on provincial Crown land. '
            'A defined campsite is a space recorded in the inventory. Check the official listing for access roads, fees, seasonal restrictions and closures before travelling.</p>',
            '<nav aria-label="Natural resource districts"><h2>Choose a district</h2><ul>']
    for idx,district in enumerate(districts):
        body.append(f'<li><a href="#district-{idx+1}">{escape(district)}</a> ({len(districts[district])})</li>')
    body.append('</ul></nav>')
    for idx,(district, rows) in enumerate(districts.items()):
        body.append(f'<section id="district-{idx+1}"><h2>{escape(district)}</h2><ul>')
        for ident,name,count in rows:
            body.append(f'<li><a href="{OFFICIAL}{escape(ident)}">{escape(name)}</a> ({escape(ident)}) · {count} defined campsite{"s" if count != 1 else ""}</li>')
        body.append('</ul></section>')
    body.append(f'<section><h2>Coverage and source</h2><p>Province of British Columbia, <a href="{SOURCE}">Recreation Polygons</a>, checked {escape(data["checked"])}. '
                'Includes active recreation site projects with a positive defined campsite count. Recreation reserves, trails and records with zero or unknown counts are outside this list. '
                'One record per forest file ID. The listed number does not indicate vacancies.</p><p><a href="https://www2.gov.bc.ca/gov/content/data/open-data/open-government-licence-bc">Open Government Licence – British Columbia</a>. '
                '<a href="../">BC Parks visit guides</a> · <a href="/campcalendar/">Nova Scotia Camp Calendar</a>.</p></section>')
    return title,description,''.join(body)


if __name__ == '__main__':
    refresh(force=True)

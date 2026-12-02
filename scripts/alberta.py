"""Render a reviewed Alberta camping comparison independently of the BC feeds."""
from datetime import date
from html import escape
import json

SLUG = 'alberta-public-land-camping'
TITLE = 'Alberta public-land camping passes and campground fees'
PASS = 'https://www.alberta.ca/public-lands-camping-pass'
VEHICLE = 'https://www.alberta.ca/kananaskis-conservation-pass'
CAMPING = 'https://www.alberta.ca/camping-on-public-land'


def content(root):
    data = json.loads((root / 'config/alberta-camping.json').read_text())
    reviewed = date.fromisoformat(data['reviewed']).strftime('%B %d, %Y').replace(' 0', ' ')
    short, annual = data['short_pass'], data['annual_pass']
    cards, lines = [], []
    for area in data['areas']:
        name, region, slug = (escape(area[k]) for k in ('name', 'region', 'slug'))
        nightly = area.get('nightly')
        rule = f'${nightly} per unserviced campsite per night' if nightly else 'Public Lands Camping Pass per eligible adult'
        amount = 3 * nightly if nightly else 2 * short
        lines.append(f'<tr data-nightly="{nightly or 0}"><th scope="row"><a href="#{slug}">{name}</a></th>'
                     f'<td data-amount>${amount}</td></tr>')
        cards.append(f'<section id="{slug}"><h2>{name}</h2><p class="edition">{region}</p><p><strong>{rule}.</strong> '
                     f'{escape(area["details"])}</p><a href="{escape(area["url"], quote=True)}">Official {name} '
                     'map and visitor information</a></section>')

    description = ('Compare passes and campsite costs at Stud Creek Road, Willow Creek, Panther Corners, '
                   'Waiparous Creek and Interlakes. See local camping rules and official maps.')
    body = f'''<p class="trail"><a href="../">All Park Ready guides</a></p><h1>{TITLE}</h1>
<p class="lead">{description}</p><p class="edition">Provincial rules and posted rates reviewed {reviewed} (UTC). Check the
official maps, season dates, fire restrictions and closures before travelling. A listed location does not establish availability.</p>
<section id="compare"><h2>What would this camping trip cost?</h2>
<p>Compare the base camping charge in Canadian dollars for one unserviced site or one group random camping.
Count only adults who need to buy a new Public Lands Camping Pass. Children under 18, exempt campers and people with a valid pass add no new pass charge.</p>
<form id="camp-cost" data-short="{short}" data-annual="{annual}" hidden><label>Adults needing a new pass
<select id="camp-adults">{options(0, 12, 2)}</select></label><label>Consecutive nights
<select id="camp-nights">{options(1, 14, 3)}</select></label></form>
<p id="camp-example" aria-live="polite">2 adults needing passes · 3 nights · 1 campsite</p>
<table class="camp-table"><thead><tr><th scope="col">Camping area</th><th scope="col">Base charge</th></tr></thead>
<tbody>{''.join(lines)}</tbody></table>
<p>For the three public-land locations, a three-night pass costs ${short} per person. For longer trips the comparison uses the
${annual} annual pass, which costs less than two short passes. Alberta charges residents and non-residents the same rate.
Allow for the $3.25 processing fee plus GST per transaction and an $8 one-time Wildlife Identification Number if you need one.</p>
<p>At the two established campgrounds, the base charge covers one site. An additional vehicle pass can apply at Interlakes.
Reservation fees, separate vehicle passes and other extras are outside the comparison. Check permitted site occupancy for your group.</p></section>
{''.join(cards)}
<section><h2>Which pass applies?</h2>
<p>The <a href="{PASS}">Public Lands Camping Pass rules, exemptions and boundary map</a> cover overnight random camping in the Eastern Slopes pass area.
Day visits and established campgrounds that charge a nightly fee are exempt. Check the map for your exact location. For agricultural lease land,
contact the leaseholder before accessing the land. Alberta limits a stay in one random camping spot to 14 days.</p>
<p>The <a href="{VEHICLE}">Kananaskis Conservation Pass</a> applies to vehicles parked in its own area.
The personal-vehicle rate is $15 per day or $90 per year. Check the pass page for free days, exemptions and the boundary.</p>
<p><a href="{CAMPING}">Alberta’s public-land camping guidance</a> explains designated nodes, established campgrounds and random camping.</p></section>
<script type="module" src="../../alberta-camping.mjs"></script>'''
    return TITLE, description, body


def options(low, high, selected):
    return ''.join(f'<option{" selected" if i == selected else ""}>{i}</option>' for i in range(low, high + 1))

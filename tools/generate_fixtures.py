"""Generate the bundled, OBVIOUSLY-FICTIONAL sample HTML fixtures.

These fixtures stand in for the kind of "company directory" / "listing" pages a
real scraper would fetch. They ship in the repo so the scraping technique can be
demonstrated with ZERO config and NO live network calls.

Run once (committed output lives in ../fixtures/):

    python tools/generate_fixtures.py

Every record here is fake by construction: well-known FICTIONAL company names,
example.com / example.org emails, and reserved-for-fiction 555-01xx phone
numbers (per the North American Numbering Plan, 555-0100..555-0199 are set
aside precisely so they can never be a real subscriber line).
"""
from __future__ import annotations

import html
from pathlib import Path

FIXTURES_DIR = Path(__file__).resolve().parent.parent / "fixtures"

# (company, contact, role, email_user, phone_last4, website, industry, city, country, employees_text)
RECORDS = [
    ("Acme Corporation", "Wile Coyote", "Head of Procurement", "wile.coyote", "0101", "acme.example.com", "Manufacturing", "Phoenix", "United States", "320 employees"),
    ("Globex Corporation", "Hank Scorpio", "VP Operations", "hank.scorpio", "0102", "globex.example.com", "Manufacturing", "Cypress Creek", "United States", "1,400 employees"),
    ("Initech", "Bill Lumbergh", "Division Manager", "bill.lumbergh", "0103", "initech.example.com", "SaaS", "Austin", "United States", "85 employees"),
    ("Umbra Solutions", "Dana Reyes", "Founder", "dana.reyes", "0104", "umbra.example.org", "SaaS", "Toronto", "Canada", "9 employees"),
    ("Vandelay Industries", "Art Vandelay", "Director of Sales", "art.vandelay", "0105", "vandelay.example.com", "E-commerce", "New York", "United States", "47 employees"),
    ("Wayne Enterprises", "Lucius Fox", "CTO", "lucius.fox", "0106", "wayne.example.com", "Manufacturing", "Gotham", "United States", "5,000 employees"),
    ("Stark Industries", "Pepper Potts", "CEO", "pepper.potts", "0107", "stark.example.com", "Manufacturing", "Los Angeles", "United States", "8,200 employees"),
    ("Wonka Industries", "Charlie Bucket", "Operations Lead", "charlie.bucket", "0108", "wonka.example.org", "Manufacturing", "London", "United Kingdom", "210 employees"),
    ("Cyberdyne Systems", "Miles Dyson", "Head of R&D", "miles.dyson", "0109", "cyberdyne.example.com", "SaaS", "Sunnyvale", "United States", "640 employees"),
    ("Hooli", "Gavin Belson", "Chief Executive", "gavin.belson", "0110", "hooli.example.com", "SaaS", "Palo Alto", "United States", "12,000 employees"),
    ("Pied Piper", "Richard Hendricks", "Founder & CEO", "richard.hendricks", "0111", "piedpiper.example.org", "SaaS", "Palo Alto", "United States", "6 employees"),
    ("Soylent Corp", "Thaddeus Green", "Procurement Manager", "t.green", "0112", "soylent.example.com", "Food & Beverage", "New York", "United States", "1,100 employees"),
    ("Massive Dynamic", "Nina Sharp", "COO", "nina.sharp", "0113", "massivedynamic.example.com", "Healthcare", "Boston", "United States", "3,300 employees"),
    ("Aperture Science", "Cara Lyn", "Lab Operations", "cara.lyn", "0114", "aperture.example.org", "Healthcare", "Cleveland", "United States", "150 employees"),
    ("Tyrell Corporation", "Eldon Tyrell", "Chairman", "eldon.tyrell", "0115", "tyrell.example.com", "SaaS", "Los Angeles", "United States", "9,900 employees"),
    ("Nakatomi Trading", "Holly Gennaro", "Regional Director", "holly.gennaro", "0116", "nakatomi.example.com", "Logistics", "Tokyo", "Japan", "780 employees"),
    ("Bluth Company", "Michael Bluth", "President", "michael.bluth", "0117", "bluth.example.org", "Real Estate", "Newport Beach", "United States", "32 employees"),
    ("Dunder Mifflin", "Pam Beesly", "Office Administrator", "pam.beesly", "0118", "dundermifflin.example.com", "E-commerce", "Scranton", "United States", "65 employees"),
    ("Sterling Cooper", "Peggy Olson", "Account Director", "peggy.olson", "0119", "sterlingcooper.example.com", "Marketing", "New York", "United States", "120 employees"),
    ("Sirius Cybernetics", "Marvin Android", "Head of Engineering", "marvin.android", "0120", "sirius.example.org", "SaaS", "Manchester", "United Kingdom", "430 employees"),
    ("Buy n Large", "Shelby Forthright", "Chief Buyer", "shelby.forthright", "0121", "bnl.example.com", "E-commerce", "Phoenix", "United States", "15,000 employees"),
    ("Virtucon", "Number Two", "VP Finance", "number.two", "0122", "virtucon.example.com", "Fintech", "Seattle", "United States", "540 employees"),
    ("Spacely Sprockets", "Cosmo Spacely", "Owner", "cosmo.spacely", "0123", "spacely.example.org", "Manufacturing", "Orbit City", "United States", "88 employees"),
    ("Monsters Inc", "James Sullivan", "Operations Director", "james.sullivan", "0124", "monstersinc.example.com", "Logistics", "Monstropolis", "United States", "2,100 employees"),
    ("Planet Express", "Hubert Farnsworth", "Founder", "hubert.farnsworth", "0125", "planetexpress.example.org", "Logistics", "New New York", "United States", "12 employees"),
    ("Wernham Hogg", "David Brent", "Branch Manager", "david.brent", "0126", "wernhamhogg.example.com", "E-commerce", "Slough", "United Kingdom", "54 employees"),
    ("Omni Consumer Products", "Dick Jones", "SVP", "dick.jones", "0127", "ocp.example.com", "Manufacturing", "Detroit", "United States", "7,400 employees"),
    ("Vault-Tec", "Stanley Armstrong", "Facilities Lead", "stanley.armstrong", "0128", "vaulttec.example.org", "Manufacturing", "Boston", "United States", "990 employees"),
    ("Abstergo Industries", "Warren Vidic", "Research Director", "warren.vidic", "0129", "abstergo.example.com", "Healthcare", "Montreal", "Canada", "2,600 employees"),
    ("Encom", "Alan Bradley", "CTO", "alan.bradley", "0130", "encom.example.com", "SaaS", "San Francisco", "United States", "1,250 employees"),
    ("Contoso Ltd", "Nancy Davolio", "Sales Manager", "nancy.davolio", "0131", "contoso.example.com", "Fintech", "Berlin", "Germany", "260 employees"),
    ("Fabrikam Inc", "Andrew Fuller", "VP Sales", "andrew.fuller", "0132", "fabrikam.example.com", "Manufacturing", "Munich", "Germany", "410 employees"),
    ("Northwind Traders", "Janet Leverling", "Buyer", "janet.leverling", "0133", "northwind.example.org", "E-commerce", "Hamburg", "Germany", "73 employees"),
    ("Adventure Works", "Margaret Peacock", "Procurement", "margaret.peacock", "0134", "adventureworks.example.com", "Hospitality", "Sydney", "Australia", "180 employees"),
    ("Tailspin Toys", "Steven Buchanan", "Owner", "steven.buchanan", "0135", "tailspin.example.org", "E-commerce", "Melbourne", "Australia", "21 employees"),
    ("Wide World Importers", "Michael Suyama", "Import Lead", "michael.suyama", "0136", "wideworld.example.com", "Logistics", "Auckland", "New Zealand", "140 employees"),
    ("Litware Inc", "Robert King", "Engineering Manager", "robert.king", "0137", "litware.example.com", "SaaS", "Dublin", "Ireland", "95 employees"),
    ("Proseware Inc", "Laura Callahan", "Head of Growth", "laura.callahan", "0138", "proseware.example.org", "Marketing", "Amsterdam", "Netherlands", "62 employees"),
    ("Trey Research", "Anne Dodsworth", "Research Lead", "anne.dodsworth", "0139", "treyresearch.example.com", "Healthcare", "Stockholm", "Sweden", "330 employees"),
    ("Gekko & Co", "Gordon Gekko", "Managing Partner", "gordon.gekko", "0140", "gekko.example.com", "Fintech", "New York", "United States", "44 employees"),
    ("Prestige Worldwide", "Brennan Huff", "Co-Founder", "brennan.huff", "0141", "prestige.example.org", "Hospitality", "Catalina", "United States", "7 employees"),
    ("Los Pollos Holdings", "Gus Fring", "Owner", "gus.fring", "0142", "lospollos.example.com", "Food & Beverage", "Albuquerque", "United States", "260 employees"),
    ("Genco Pura", "Tom Hagen", "Consigliere", "tom.hagen", "0143", "genco.example.com", "Food & Beverage", "New York", "United States", "150 employees"),
    ("Frobozz Magic Co", "Lord Dimwit", "Operations", "lord.dimwit", "0144", "frobozz.example.org", "Manufacturing", "Quendor", "United States", "33 employees"),
    ("Duff Brewing", "Barney Gumble", "Distribution Lead", "barney.gumble", "0145", "duff.example.com", "Food & Beverage", "Springfield", "United States", "470 employees"),
    ("Globo Gym", "White Goodman", "CEO", "white.goodman", "0146", "globogym.example.org", "Hospitality", "Las Vegas", "United States", "210 employees"),
    ("Rekall Inc", "Douglas Quaid", "Sales Lead", "douglas.quaid", "0147", "rekall.example.com", "SaaS", "San Diego", "United States", "58 employees"),
    ("Delos Destinations", "Robert Ford", "Park Director", "robert.ford", "0148", "delos.example.com", "Hospitality", "Dubai", "United Arab Emirates", "1,900 employees"),
    ("Sombra Solutions", "Olivia Vasquez", "Founder", "olivia.vasquez", "0149", "sombra.example.org", "Fintech", "Mexico City", "Mexico", "26 employees"),
    ("Initrode", "Peter Gibbons", "Systems Lead", "peter.gibbons", "0150", "initrode.example.com", "SaaS", "Austin", "United States", "140 employees"),
    ("Stockton Holdings", "Marla Singer", "Investment Analyst", "marla.singer", "0151", "stockton.example.com", "Fintech", "Singapore", "Singapore", "380 employees"),
    ("Nordyne Defense", "Hadley Carter", "Program Manager", "hadley.carter", "0152", "nordyne.example.org", "Manufacturing", "Ottawa", "Canada", "720 employees"),
    ("Bubba Gump Co", "Forrest Day", "Regional Lead", "forrest.day", "0153", "bubbagump.example.com", "Food & Beverage", "Bayou La Batre", "United States", "260 employees"),
    ("Stay Puft Brands", "Raymond Stantz", "Brand Manager", "raymond.stantz", "0154", "staypuft.example.org", "Food & Beverage", "New York", "United States", "95 employees"),
    ("Weyland Trading", "Meredith Vickers", "Operations VP", "meredith.vickers", "0155", "weyland.example.com", "Logistics", "Singapore", "Singapore", "4,200 employees"),
    ("Oscorp Labs", "Harry Osborn", "Research Manager", "harry.osborn", "0156", "oscorp.example.com", "Healthcare", "New York", "United States", "1,600 employees"),
    ("Black Mesa", "Gordon Freeman", "Lead Scientist", "gordon.freeman", "0157", "blackmesa.example.org", "Healthcare", "Las Cruces", "United States", "880 employees"),
    ("Springfield Atomics", "Monty Burns", "Owner", "monty.burns", "0158", "atomics.example.com", "Manufacturing", "Springfield", "United States", "640 employees"),
    ("Compu-Hyper-Net", "Homer Day", "IT Lead", "homer.day", "0159", "chgmn.example.org", "SaaS", "Springfield", "United States", "11 employees"),
    ("Lucerne Publishing", "Maria Hill", "Editor-in-Chief", "maria.hill", "0160", "lucerne.example.com", "Marketing", "Geneva", "Switzerland", "130 employees"),
    ("Adatum Corp", "Erin Hughes", "Head of IT", "erin.hughes", "0161", "adatum.example.com", "Fintech", "Toronto", "Canada", "240 employees"),
    ("Wingtip Toys", "Carlos Mendez", "Owner", "carlos.mendez", "0162", "wingtip.example.org", "E-commerce", "Madrid", "Spain", "18 employees"),
    ("Margie's Travel", "Margie Stone", "Director", "margie.stone", "0163", "margies.example.com", "Hospitality", "Lisbon", "Portugal", "40 employees"),
    # A couple of deliberate near-duplicates across sources to exercise dedupe:
    ("Acme Corp", "Wile E. Coyote", "Procurement Head", "wile.coyote", "0101", "acme.example.com", "Manufacturing", "Phoenix", "United States", "around 300 staff"),
    ("Initech LLC", "William Lumbergh", "Manager", "bill.lumbergh", "0103", "initech.example.com", "SaaS", "Austin", "United States", "~80 people"),
]


def _email(user: str, website: str) -> str:
    domain = website.split("//")[-1]
    return f"{user}@{domain}"


def _phone_simple(last4: str) -> str:
    return f"+1-555-{last4}"


# ---------------------------------------------------------------------------
# Each source uses a DIFFERENT HTML shape so the scraper has to demonstrate
# real, structure-specific parsing (tables, cards, definition lists, list items).
# ---------------------------------------------------------------------------

def build_table_page(records, title) -> str:
    rows = []
    for r in records:
        company, contact, role, user, last4, web, ind, city, country, emp = r
        rows.append(f"""      <tr class="lead-row">
        <td class="company">{html.escape(company)}</td>
        <td class="contact">{html.escape(contact)}</td>
        <td class="role">{html.escape(role)}</td>
        <td class="email">{html.escape(_email(user, web))}</td>
        <td class="phone">{html.escape(_phone_simple(last4))}</td>
        <td class="website">{html.escape(web)}</td>
        <td class="industry">{html.escape(ind)}</td>
        <td class="location">{html.escape(city)}, {html.escape(country)}</td>
        <td class="size">{html.escape(emp)}</td>
      </tr>""")
    body = "\n".join(rows)
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{html.escape(title)}</title></head>
<body>
  <h1>{html.escape(title)}</h1>
  <p class="note">FICTIONAL sample directory — for LeadForge demo use only.</p>
  <table id="directory">
    <thead>
      <tr><th>Company</th><th>Contact</th><th>Role</th><th>Email</th><th>Phone</th><th>Website</th><th>Industry</th><th>Location</th><th>Size</th></tr>
    </thead>
    <tbody>
{body}
    </tbody>
  </table>
</body>
</html>
"""


def build_card_page(records, title) -> str:
    cards = []
    for r in records:
        company, contact, role, user, last4, web, ind, city, country, emp = r
        cards.append(f"""    <div class="company-card" data-industry="{html.escape(ind)}">
      <h2 class="name">{html.escape(company)}</h2>
      <p class="person"><span class="contact-name">{html.escape(contact)}</span> &middot; <span class="title">{html.escape(role)}</span></p>
      <ul class="contact-info">
        <li class="email">{html.escape(_email(user, web))}</li>
        <li class="tel">{html.escape(_phone_simple(last4))}</li>
        <li class="site"><a href="https://{html.escape(web)}">{html.escape(web)}</a></li>
      </ul>
      <p class="meta"><span class="hq">{html.escape(city)}, {html.escape(country)}</span> | <span class="headcount">{html.escape(emp)}</span></p>
    </div>""")
    body = "\n".join(cards)
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{html.escape(title)}</title></head>
<body>
  <header><h1>{html.escape(title)}</h1>
  <p class="note">FICTIONAL sample listings — LeadForge demo fixture, not real businesses.</p></header>
  <main id="listings">
{body}
  </main>
</body>
</html>
"""


def build_deflist_page(records, title) -> str:
    arts = []
    for r in records:
        company, contact, role, user, last4, web, ind, city, country, emp = r
        arts.append(f"""    <article class="member">
      <h3 class="org">{html.escape(company)}</h3>
      <dl>
        <dt>Contact</dt><dd class="contact">{html.escape(contact)}, {html.escape(role)}</dd>
        <dt>Email</dt><dd class="email">{html.escape(_email(user, web))}</dd>
        <dt>Phone</dt><dd class="phone">{html.escape(_phone_simple(last4))}</dd>
        <dt>Web</dt><dd class="web">{html.escape(web)}</dd>
        <dt>Sector</dt><dd class="sector">{html.escape(ind)}</dd>
        <dt>Based in</dt><dd class="based">{html.escape(city)}, {html.escape(country)}</dd>
        <dt>Headcount</dt><dd class="headcount">{html.escape(emp)}</dd>
      </dl>
    </article>""")
    body = "\n".join(arts)
    return f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>{html.escape(title)}</title></head>
<body>
  <h1>{html.escape(title)}</h1>
  <p class="note">FICTIONAL member roster for the LeadForge demo. No real data.</p>
  <section id="members">
{body}
  </section>
</body>
</html>
"""


def main() -> None:
    FIXTURES_DIR.mkdir(exist_ok=True)
    # Split the records across four fixtures with different HTML shapes.
    a = RECORDS[0:17]
    b = RECORDS[17:34]
    c = RECORDS[34:50]
    d = RECORDS[50:]  # includes the deliberate duplicates at the tail

    pages = {
        "acme-business-directory.html": build_table_page(a, "Greater Metro Business Directory (Sample)"),
        "globex-vendor-listings.html": build_card_page(b, "Globex Vendor Network — Listings (Sample)"),
        "initech-chamber-roster.html": build_deflist_page(c, "Tri-County Chamber of Commerce Roster (Sample)"),
        "vandelay-supplier-index.html": build_table_page(d, "Vandelay Supplier Index (Sample)"),
    }
    for name, content in pages.items():
        (FIXTURES_DIR / name).write_text(content, encoding="utf-8")
        print(f"wrote {name} ({len(content):,} bytes)")
    total = len(a) + len(b) + len(c) + len(d)
    print(f"total records across fixtures: {total}")


if __name__ == "__main__":
    main()

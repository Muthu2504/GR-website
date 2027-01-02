"""Build the Groods sub-pages from index.html.

Run from anywhere:   python tools/build_pages.py

Pages it writes (do not edit these by hand, re-run this script instead):
  food-/parcel-/medicine-/grocery-delivery-tirupur/index.html   (SERVICES below)
  restaurants/index.html and restaurants/<name>-tirupur/index.html
  biryani-delivery-tirupur/index.html                          (POST below)

The header icons, contact block, mobile bar and after-hours popup are copied
from index.html, so change them there and re-run.

Add a restaurant:
  1. Put a 480x360 .webp in assets/partners/.
  2. Copy one <li class="pcard">...</li> in the partners section of index.html,
     change the name, image, alt text and the WhatsApp message, and the
     /restaurants/<name>-tirupur/ link (lowercase, spaces -> hyphens).
  3. Run this script. It creates the restaurant page and adds it to the
     /restaurants/ list and the food delivery page.
  4. Add the new page URL to sitemap.xml (or run with --sitemap).

Bump CSS_V / JS_V below (and the ?v= in index.html) after changing
assets/site.css or assets/site.js so browsers fetch the new file.
"""
import html, json, os, re, sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

def block(start, end):
    i = idx.index(start); j = idx.index(end, i) + len(end)
    return idx[i:j]

# The homepage ships both small stylesheets with the HTML to avoid blocking
# the first render on two extra connections. Keep the shared CSS authoritative.
def inline_home_css():
    sheets = []
    for name in ('site.css', 'buttons.css'):
        with open(os.path.join(ROOT, 'assets', name), encoding='utf-8') as f:
            sheets.append(f.read().strip())
    return '<style id="home-css">\n' + '\n'.join(sheets) + '\n</style>'

updated = idx.replace(block('<style id="home-css">', '</style>'), inline_home_css())
if updated != idx:
    with open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(updated)
    idx = updated

FONTS = block('<!-- Site fonts -->', '<!-- End site fonts -->')
GTAG = block('<!-- Google Tag Manager -->', '<!-- End Google Tag Manager -->\n')
SPRITE = block('<!-- icons -->', '</svg>\n\n<header')[:-len('\n\n<header')]
CONTACT = block('<!-- CONTACT -->', '</section>')
BAR = block('<!-- mobile sticky actions -->', '</dialog>')
SITE = 'https://groods.in'
WA = 'https://wa.me/919092162170?text='
REVIEWS = 'https://share.google/To2bdziSfGjPuQKso'

SERVICES = {
 'food': dict(slug='food-delivery-tirupur', name='Food delivery', short='Food',
   title='Food Delivery in Tirupur – Order on WhatsApp | Groods',
   desc='Food delivery in Tirupur from Hotel Sri Surya, Sasi Briyani Hotel, Junior Kuppanna and any restaurant you like. No app needed: WhatsApp or call 90921 62170.',
   h1='Food delivery in <em>Tirupur</em>',
   lead='Hungry? Tell us the restaurant and the dishes. Our rider picks up your meal hot and brings it to your door, from our partner restaurants or any restaurant in Tirupur.',
   wa='Hi Groods, I would like to order food.', img=('rider-food.webp', 373, 543, False),
   alt='Groods rider delivering food in Tirupur',
   h2='Your favourite Tirupur restaurants, delivered',
   body=['Looking for a food delivery app in Tirupur? With Groods you can order without installing one. Send us your order on WhatsApp or call us, and we pick it up from the restaurant and deliver it to your home or office.',
         'Order from one of our partner restaurants below, or ask us to pick up from any other restaurant in Tirupur. Biryani, meals, parottas, grills, sandwiches, pizza and desserts are all welcome.'],
   box='What you can order', points=[('Biryani and meals','From Tirupur’s favourite biryani hotels and messes.'),('Snacks, sandwiches and pizza','For a quick bite at home or at work.'),('Cakes and desserts','Handled carefully so they arrive in one piece.'),('Any restaurant you choose','Not on our list? Just tell us where to pick up.')],
   faq=[('Which restaurants can I order from in Tirupur?','You can order from our partner restaurants, including Junior Kuppanna, Sasi Briyani Hotel, Hotel Sri Surya, The Biryani Theory and Padayappa Chettinad Hotel. You can also ask us to pick up from any other restaurant in Tirupur.'),
        ('How do I order food for delivery?','Message us on WhatsApp or call 90 921 621 70 with the restaurant name, your dishes and your delivery address. We confirm your order and send a rider.'),
        ('Do you deliver cakes for birthdays and functions?','Yes. Customers regularly use Groods for cake and dessert delivery in Tirupur, and our riders handle them with care.'),
        ('What time can I order food?','We deliver food every day from 11:00 am to 3:30 pm and from 6:00 pm to 10:00 pm.'),
        ('Is there a food delivery app in Tirupur I can use for Groods?','You don’t need one. Groods is a local delivery service in Tirupur, and you order on WhatsApp or by phone, with nothing to download. Our own app for Android and iPhone is coming soon.'),
        ('Can I order food online in Tirupur from any restaurant?','Yes. Send us the restaurant and the dishes on WhatsApp. If the restaurant is in Tirupur, we’ll check with them and pick up your order, even if it isn’t on our partner list.')]),
 'parcels': dict(slug='parcel-delivery-tirupur', name='Parcel delivery', short='Parcels',
   title='Parcel & Courier Delivery in Tirupur | Groods',
   desc='Parcel delivery in Tirupur, plus bus stand pickup and parcel booking on buses to nearby cities. WhatsApp or call 90921 62170.',
   h1='Parcel delivery in <em>Tirupur</em>',
   lead='Need something sent across town? We pick up your parcel, document or package and deliver it safely anywhere in Tirupur city.',
   wa='Hi Groods, I would like to send a parcel.', img=('parcels.webp', 520, 426, True),
   alt='Parcels ready for delivery in Tirupur',
   h2='Local pickup and drop, made simple',
   body=['Groods is a local parcel delivery service for Tirupur. Whether it is a document for your office, a package for a customer or something you forgot at home, our riders pick it up and hand it over at the other end.',
         'Share the pickup address, the drop address and what you are sending. We confirm the details with you before we pick it up.',
         'Bus pickup delivery: we collect parcels that arrive at the Tirupur bus stand and bring them to your door, and we can book your parcel on a government or private bus to a nearby city.'],
   box='What we pick up and drop', points=[('Documents and files','Office papers, forms and important documents.'),('Packages for your customers','For shops and home businesses in Tirupur.'),('Gifts and personal items','Send something to family and friends in the city.'),('Things you left behind','Keys, chargers, lunch boxes and more.'),('Bus pickup and booking','Parcels collected from the bus stand, or booked on a bus to a nearby city.')],
   faq=[('Do you deliver parcels within Tirupur?','Yes. We pick up and drop parcels, documents and packages anywhere across Tirupur city.'),
        ('How do I book a parcel pickup?','Message us on WhatsApp or call 90 921 621 70 with the pickup address, drop address and what you are sending.'),
        ('Can businesses use Groods for deliveries?','Yes. Shops and home businesses in Tirupur use Groods to deliver to their customers. Message us to get started.'),
        ('Do you offer bus pickup delivery in Tirupur?','Yes. We collect parcels from the bus stand and deliver them to your address in Tirupur. We can also book your parcel on a government or private bus to a nearby city. Message us on WhatsApp with the details and we will arrange it.'),
        ('When can I send a parcel?','We deliver every day from 11:00 am to 3:30 pm and from 6:00 pm to 10:00 pm.')]),
 'medicines': dict(slug='medicine-delivery-tirupur', name='Medicine delivery', short='Medicines',
   title='Medicine Home Delivery in Tirupur | Groods',
   desc='Medicine home delivery in Tirupur. We pick up prescription and everyday medicines from licensed medical shops. WhatsApp or call 90921 62170.',
   h1='Medicine delivery in <em>Tirupur</em>',
   lead='Stay home and rest. We pick up your prescription and everyday medicines from licensed medical shops in Tirupur and bring them to your door.',
   wa='Hi Groods, I need to order medicines.', img=('medicines.webp', 509, 390, True),
   alt='Medicines delivered at home in Tirupur',
   h2='Medicines at your door, from shops you trust',
   body=['Groods delivers medicines at home across Tirupur. We buy them from licensed medical shops, so you get the right medicines without stepping out.',
         'Send us the list of medicines, or a photo of your prescription, on WhatsApp. Tell us if you prefer a particular medical shop and we will go there.'],
   box='How we help', points=[('Prescription medicines','Share your prescription on WhatsApp.'),('Everyday medicines','Pain relief, cold and fever, first aid and more.'),('Your preferred medical shop','Tell us where you usually buy.'),('Care for elders at home','Order for your parents, wherever they are in Tirupur.')],
   faq=[('Can I get medicines delivered at home in Tirupur?','Yes. We pick up medicines from licensed medical shops in Tirupur and deliver them to your home.'),
        ('How do I order prescription medicines?','Send the list of medicines or a photo of your prescription on WhatsApp to 90 921 621 70. We confirm your list with you before we buy them.'),
        ('Can you buy from a specific medical shop?','Yes. Tell us the medical shop you prefer and we will pick up your medicines from there.'),
        ('Can I order medicines for my parents?','Yes. Place the order from anywhere and give us their address in Tirupur. We will deliver to them.'),
        ('When do you deliver medicines?','We deliver every day from 11:00 am to 3:30 pm and from 6:00 pm to 10:00 pm.')]),
 'groceries': dict(slug='grocery-delivery-tirupur', name='Grocery delivery', short='Groceries',
   title='Grocery Delivery in Tirupur – Daily Essentials | Groods',
   desc='Grocery delivery in Tirupur. Send your list on WhatsApp and we bring daily essentials and fresh items from the shop to your home. Call 90921 62170.',
   h1='Grocery delivery in <em>Tirupur</em>',
   lead='Skip the trip to the shop. Send us your grocery list and we will bring your daily essentials and fresh items to your home.',
   wa='Hi Groods, I would like to order groceries.', img=('groceries-cart.webp', 703, 720, False),
   alt='Grocery cart for home delivery in Tirupur',
   h2='Your grocery list, delivered',
   body=['Groods is a local grocery delivery service in Tirupur. Send us your list on WhatsApp, and we buy the items from the shop and deliver them to your door.',
         'Have a favourite store? Tell us which one and we will shop there for you.'],
   box='What we can bring', points=[('Daily essentials','Rice, dal, oil, milk, bread and more.'),('Fresh items','Vegetables, fruits and everyday fresh produce.'),('Household needs','Cleaning supplies and other home items.'),('From your favourite store','Tell us where you like to shop.')],
   faq=[('Do you deliver groceries in Tirupur?','Yes. Send us your grocery list and we will deliver your daily essentials and fresh items to your home in Tirupur.'),
        ('How do I order groceries?','Message your grocery list on WhatsApp to 90 921 621 70, or call us. Tell us the shop if you have a favourite.'),
        ('How do I pay for groceries?','You can pay online or pay on delivery.'),
        ('When do you deliver groceries?','We deliver every day from 11:00 am to 3:30 pm and from 6:00 pm to 10:00 pm.'),
        ('Is there a minimum order?','Just tell us what you need and we will confirm your order with you.')]),
}

def rslug(n): return re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-') + '-tirupur'
# (group, name, img, wa) from the homepage partner cards, in page order
REST = []
for gm in re.finditer(r'<h3 class="p-title">([^<]+)</h3>\s*<ul class="p-grid">(.*?)</ul>', idx, re.S):
    grp = html.unescape(gm.group(1))
    for m in re.finditer(r'<img src="([^"]+)"[^>]*><h4>([^<]+)</h4></a><a class="p-cta" href="([^"]+)"', gm.group(2)):
        REST.append(dict(group=grp, img='/' + m.group(1), name=m.group(2), wa=m.group(3), slug=rslug(m.group(2))))
PARTNERS = [(r['wa'], r['name']) for r in REST]
PARTNER_URL = {r['name']: r['wa'] for r in REST}
PAGE_URL = {r['name']: f"/restaurants/{r['slug']}/" for r in REST}
PROMO = block('<a class="promo rv" href="/biryani-delivery-tirupur/">', '</a>').replace('src="assets/', 'src="/assets/')
CSS_V = 'v=13'
BUTTONS = '\n<link rel="stylesheet" href="/assets/buttons.css?v=1">'  # loaded last on every page
JS_V = 'v=7'

AREAS = ['Avinashi Road', 'Palladam Road', 'Kangeyam Road', 'Dharapuram Road', 'P.N. Road', 'Kumar Nagar',
         'Anupparpalayam', '15 Velampalayam', 'Veerapandi', 'Nallur', 'Rayapuram', 'Mannarai',
         'New Bus Stand', 'Old Bus Stand']
CITY = {"@type": "City", "name": "Tirupur", "alternateName": ["Tiruppur", "திருப்பூர்"]}
CALL_TA = 'WhatsApp அல்லது அழைக்கவும்: 90 921 621 70.'
TA = {
  'home': 'திருப்பூர் முழுவதும் உணவு, பார்சல், மருந்து மற்றும் மளிகை பொருட்கள் டெலிவரி.',
  'food': 'திருப்பூரில் உணவு டெலிவரி – உங்களுக்கு பிடித்த உணவகங்களிலிருந்து உங்கள் வீட்டிற்கு.',
  'parcels': 'திருப்பூரில் பார்சல் டெலிவரி – நகரம் முழுவதும் பிக்கப் மற்றும் டிராப்.',
  'medicines': 'திருப்பூரில் மருந்து டெலிவரி – உரிமம் பெற்ற மருந்தகங்களிலிருந்து உங்கள் வீட்டிற்கு.',
  'groceries': 'திருப்பூரில் மளிகை பொருட்கள் டெலிவரி – தினசரி தேவைகள் உங்கள் வீட்டு வாசலுக்கு.',
}

SPELL = {  # other ways people spell / search the same restaurant
    'Four Monkeys': ['4 Monkeys', 'Four Monkeys Dine In', 'FourMonkeys', 'ஃபோர் மங்கீஸ்'],
    'Hotel Sri Surya': ['Hotel Surya', 'Sri Surya Hotel', 'Surya Hotel', 'Hotel Sree Surya', 'ஸ்ரீ சூர்யா ஹோட்டல்', 'Hotel Sir Surya'],
    'Sandwich 99': ['Sandwich99', 'Sandwich-99', 'சாண்ட்விச் 99'],
    'Sasi Briyani Hotel': ['Sasi Biryani Hotel', 'Sasi Biriyani Hotel', 'Sasi Biryani', 'சசி பிரியாணி ஹோட்டல்'],
    'Junior Kuppanna': ['Junior Kuppana', 'Jr Kuppanna', 'Hotel Junior Kuppanna', 'ஜூனியர் குப்பண்ணா'],
    'Chettiar Kadai': ['Chettiyar Kadai', 'Chettiar Kadai Tirupur', 'செட்டியார் கடை'],
    'The Biryani Theory': ['Biryani Theory', 'The Briyani Theory', 'தி பிரியாணி தியரி'],
    'Hotel New Mohan': ['New Mohan Hotel', 'New Mohan', 'நியூ மோகன் ஹோட்டல்'],
    'The Bay Grill': ['Bay Grill', 'Bay Grill Tirupur', 'தி பே கிரில்'],
    'Hotel Maniam Classic': ['Maniam Classic', 'Maniam Classic Restaurant', 'மணியம் கிளாசிக்'],
    'The Kitchen Drama': ['Kitchen Drama', 'Kitchen Drama Tirupur', 'தி கிச்சன் டிராமா'],
    'Aroma': ['Aroma Restaurant', 'Aroma Restaurant Tirupur', 'அரோமா'],
    'Padayappa Chettinad Hotel': ['Padayappa Hotel', 'Padaiyappa Chettinad Hotel', 'படையப்பா செட்டிநாடு உணவகம்'],
    'Udumalai Mess': ['Udumalai Mess Tirupur', 'உடுமலை மெஸ்'],
    'Qasr Laban': ['Qasar Laban', 'Kasr Laban', 'கஸ்ர் லபன்'],
    'Dindigul Sri Alagappa Briyani': ['Dindigul Sri Alagappa Biryani', 'Dindigul Alagappa Biryani', 'Alagappa Biryani', 'Alagappa Briyani', 'திண்டுக்கல் ஸ்ரீ அழகப்பா பிரியாணி'],
    'Dindigul Venu Briyani': ['Dindigul Venu Biryani', 'Dindigul Venu Biriyani', 'Venu Biryani', 'Venu Briyani', 'திண்டுக்கல் வேணு பிரியாணி'],
}
def areas_section(what, ta):
    chips = ''.join(f'<li>{a}</li>' for a in AREAS)
    return f'''<section class="sec areas-sec" id="areas">
  <div class="wrap">
    <div class="sec-head rv">
      <span class="eyebrow">Areas we cover</span>
      <h2>Delivering across Tirupur</h2>
      <p>Groods delivers {what} across Tirupur (also spelt Tiruppur), including these areas:</p>
    </div>
    <ul class="area-list rv">{chips}</ul>
    <p class="area-note rv">Don’t see your area? <a href="{WA}{quote('Hi Groods, do you deliver to my area?')}" target="_blank" rel="noopener">Ask us on WhatsApp</a>. We cover most of Tirupur city.</p>
    <p class="ta-line rv" lang="ta">{ta} {CALL_TA}</p>
  </div>
</section>'''

def shell(*, title, desc, url, img, w, h, lds, wa, main, og_type='website', social_title=None, order_context=False, styles='', nav_links=None, social_image_alt=None, social_desc=None):
    nav_links = nav_links or [('/#what','What we do'),('/#how','How to order'),('/#reviews','Reviews'),
                              ('/#about','About us'),('/#faq','FAQ'),('#contact','Contact')]
    nav = ''.join(f'<a href="{html.escape(href)}">{html.escape(label)}</a>' for href, label in nav_links)
    social_title = html.escape(social_title or title)
    social_desc = html.escape(social_desc or desc)
    image_meta = ''
    if social_image_alt:
        alt = html.escape(social_image_alt)
        image_meta = f'\n<meta property="og:image:alt" content="{alt}">\n<meta name="twitter:image:alt" content="{alt}">'
    contact, bar = CONTACT, BAR
    if order_context:
        default_order = WA + quote('Hi Groods, I would like to place an order.')
        contact = contact.replace(default_order, wa)
        bar = bar.replace(default_order, wa)
    title = html.escape(title); desc = html.escape(desc)
    lds = '\n'.join(f'<script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False)}\n</script>' for x in lds)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{GTAG}<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#F45146">
<meta name="geo.region" content="IN-TN">
<meta name="geo.placename" content="Tirupur">
<meta name="geo.position" content="11.1085;77.3411">
<meta name="ICBM" content="11.1085, 77.3411">
<link rel="icon" href="/favicon-32.png?v=7" type="image/png" sizes="32x32">
<link rel="icon" href="/favicon-48.png?v=7" type="image/png" sizes="48x48">
<link rel="icon" href="/favicon-96.png?v=7" type="image/png" sizes="96x96">
<link rel="icon" href="/favicon-192.png?v=7" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png?v=7">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Groods">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{social_title}">
<meta property="og:description" content="{social_desc}">
<meta property="og:image" content="{SITE}/assets/{img}">
<meta property="og:image:width" content="{w}">
<meta property="og:image:height" content="{h}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{social_title}">
<meta name="twitter:description" content="{social_desc}">
<meta name="twitter:image" content="{SITE}/assets/{img}">{image_meta}
{FONTS}
{lds}
<link rel="stylesheet" href="/assets/site.css?{CSS_V}">{styles}{BUTTONS}
</head>
<body class="no-js">
<a class="skip" href="#main">Skip to content</a>

{SPRITE}

<header class="nav" id="nav">
  <div class="wrap">
    <a class="logo" href="/" aria-label="Groods home"><img src="/assets/groods-logo.svg" alt="Groods" width="108" height="36"></a>
    <nav class="nav-links" aria-label="Main">
      {nav}
    </nav>
    <div class="nav-cta">
      <a class="btn btn-call" href="tel:+919092162170" aria-label="Call 90 921 621 70"><svg><use href="#i-phone"/></svg><span class="t-long">Call</span></a>
      <a class="btn btn-wa" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg><span class="t-long">Order on WhatsApp</span><span class="t-short">Order</span></a>
    </div>
  </div>
</header>

<main id="main">
{main}
</main>

{contact}

<footer>
  <div class="wrap">
    <div class="foot">
      <a class="logo" href="/" aria-label="Groods home"><img src="/assets/groods-logo.svg" alt="Groods" width="108" height="36"></a>
      <nav aria-label="Footer"><a href="/#what">What we do</a><a href="/#reviews">Reviews</a><a href="/#about">About us</a><a href="/#faq">FAQ</a><a href="#contact">Contact</a></nav>
      <nav aria-label="Services"><a href="/food-delivery-tirupur/">Food delivery</a><a href="/parcel-delivery-tirupur/">Parcel delivery</a><a href="/medicine-delivery-tirupur/">Medicine delivery</a><a href="/grocery-delivery-tirupur/">Grocery delivery</a><a href="/restaurants/">Restaurants</a><a href="/biryani-delivery-tirupur/">Biryani in Tirupur</a></nav>
      <span>© <span id="yr">2026</span> Groods. Tirupur.</span>
    </div>
  </div>
</footer>

{bar}

<script defer src="/assets/site.js?{JS_V}"></script>
</body>
</html>
'''

def crumbs(items):
    lis = ''.join(f'<li><a href="{u}">{n}</a></li>' for n, u in items[:-1]) + f'<li aria-current="page">{items[-1][0]}</li>'
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'

def crumb_ld(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":SITE+u} for i,(n,u) in enumerate(items)]}

def faq_html(faq):
    def language(question):
        return ' lang="ta"' if any('\u0b80' <= ch <= '\u0bff' for ch in question) else ''
    return '\n'.join(f'      <details class="rv" name="faq"{language(q)}><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>' for q,a in faq)

def faq_ld(faq):
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}

def faq_section(heading, faq):
    return f'''<section class="sec" id="faq">
  <div class="wrap">
    <div class="sec-head rv">
      <span class="eyebrow">FAQ</span>
      <h2>{heading}</h2>
    </div>
    <div class="faq">
{faq_html(faq)}
    </div>
  </div>
</section>'''

STEPS = '''<section class="sec steps-sec" id="how">
  <div class="wrap">
    <div class="sec-head rv">
      <span class="eyebrow">How to order</span>
      <h2>Three easy steps</h2>
      <p>No app to download and nothing to sign up for.</p>
    </div>
    <div class="steps">
      <div class="step rv"><h3>Message or call us</h3><p>Tap WhatsApp or call 90 921 621 70.</p></div>
      <div class="step rv"><h3>Tell us what you need</h3><p>Share the order, pickup and drop details. We confirm your order with you.</p></div>
      <div class="step rv"><h3>We deliver</h3><p>Our rider brings it to your door. Pay online or on delivery.</p></div>
    </div>
  </div>
</section>'''

def page(key):
    s = SERVICES[key]
    path = f'/{s["slug"]}/'; url = SITE + path
    wa = WA + quote(s['wa'])
    img, w, h, wide = s['img']
    trail = [('Home', '/'), (f'{s["name"]} in Tirupur', path)]
    lds = [
      {"@context":"https://schema.org","@type":"Service","name":f'{s["name"]} in Tirupur',"serviceType":s['name'],"description":s['desc'],"url":url,
       "areaServed":CITY,"provider":{"@type":"LocalBusiness","@id":f"{SITE}/#business","name":"Groods","telephone":"+919092162170","url":f"{SITE}/"}},
      crumb_ld(trail), faq_ld(s['faq'])]
    points = '\n'.join(f'          <li><span class="tick"><svg><use href="#i-check"/></svg></span><div><b>{html.escape(b)}</b><span>{html.escape(t)}</span></div></li>' for b,t in s['points'])
    other = '\n'.join(
      f'      <a class="rv" href="/{o["slug"]}/"><b>{o["name"]}</b><span>{html.escape(o["desc"].split(". ")[0])}.</span><em>Learn more <svg><use href="#i-arrow"/></svg></em></a>'
      for k,o in SERVICES.items() if k != key)
    partners = ''; promo = ''
    if key == 'food':
        promo = '\n  <div class="wrap">\n    ' + PROMO + '\n  </div>'
        tags = '\n'.join(f'          <li><a href="{PAGE_URL[n]}">{n}</a></li>' for u,n in PARTNERS)
        partners = f'''
      <div class="svc-box rv" style="margin-top:20px">
        <h3>Order from our partner restaurants</h3>
        <ul class="tags">
{tags}
        </ul>
      </div>'''
    main = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(trail)}
      <span class="eyebrow"><span class="pulse"></span>Now delivering in Tirupur</span>
      <h1>{s["h1"]}</h1>
      <p class="lead">{html.escape(s["lead"])}</p>
      <div class="cta-row" id="heroCta">
        <a class="btn btn-wa btn-lg" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>Order on WhatsApp</a>
        <a class="btn btn-call btn-lg" href="tel:+919092162170"><svg><use href="#i-phone"/></svg>Call 90 921 621 70</a>
      </div>
      <a class="hero-rate" href="{REVIEWS}" target="_blank" rel="noopener"><span class="stars" aria-hidden="true">★★★★★</span><span><b>4.7</b> on Google · 91 reviews</span></a>
    </div>
    <div class="hero-art">
      <img{' class="wide"' if wide else ''} src="/assets/{img}" width="{w}" height="{h}" alt="{html.escape(s["alt"])}">
    </div>
  </div>
</section>

<section class="sec" id="about">
  <div class="wrap svc-body">
    <div class="rv">
      <span class="eyebrow">{s["name"]}</span>
      <h2>{html.escape(s["h2"])}</h2>
      {''.join(f'<p>{html.escape(p)}</p>' for p in s["body"])}
    </div>
    <div>
      <div class="svc-box rv">
        <h3>{s["box"]}</h3>
        <ul class="points">
{points}
        </ul>
      </div>{partners}
    </div>
  </div>{promo}
</section>

{STEPS}

{areas_section({"food":"food","parcels":"parcels","medicines":"medicines","groceries":"groceries"}[key], TA[key])}

{faq_section(f'{s["name"]} in Tirupur: FAQs', s['faq'])}

<section class="sec" id="more" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head rv" style="margin-bottom:24px"><h2>More from Groods in Tirupur</h2></div>
    <div class="other">
{other}
    </div>
  </div>
</section>'''
    return shell(title=s['title'], desc=s['desc'], url=url, img=img, w=w, h=h, lds=lds, wa=wa, main=main)

# ---------- blog post ----------
POST = dict(
  path='/biryani-delivery-tirupur/',
  title='Biryani Delivery in Tirupur: 8 Places to Order | Groods',
  desc='Order biryani in Tirupur from Dindigul Venu Briyani, Sri Alagappa, Sasi Briyani Hotel and more. Message Groods on WhatsApp for home delivery.',
  h1='Biryani delivery in Tirupur: <em>8 places you can order from</em>',
  lead='Craving biryani? These are biryani spots across Tirupur that you can get delivered to your door with Groods. Biryani, briyani or biriyani: spell it your way and just send us a WhatsApp message.',
  published='2026-11-11', modified='2026-12-26',
  picks=[
    ('Hotel Sri Surya', 'One of our partner restaurants in Tirupur and a favourite with our customers. Send us your biryani order on WhatsApp and we will deliver it hot.'),
    ('Chettiar Kadai', 'Tirupur Chettiar Kadai, a non-veg favourite in the city. Order your biryani along with their chicken dishes, and we will bring it all in one trip.'),
    ('Sasi Briyani Hotel', 'A dedicated biryani hotel and one of our regular partners in Tirupur. Tell us what you want and our rider will bring it to you hot.'),
    ('Dindigul Sri Alagappa Briyani', 'Dindigul-style biryani, right here in Tirupur. A good pick if you like the Dindigul way of making it.'),
    ('Dindigul Venu Briyani', 'A long-standing favourite on Avinashi Road in Gandhi Nagar. Try the mutton biryani with a side of mutton sukka. Order on WhatsApp and Groods will bring it to your door.'),
    ('The Biryani Theory', 'A restaurant built around biryani. Order for yourself or for the whole family.'),
    ('Junior Kuppanna', 'A well-known name in Tamil Nadu for non-veg meals. Add biryani to your order along with your other favourites.'),
    ('Padayappa Chettinad Hotel', 'Chettinad-style food in Tirupur. Pair your biryani with their other dishes in one order.'),
  ],
  more=['Hotel New Mohan', 'Udumalai Mess', 'Hotel Maniam Classic', 'Four Monkeys', 'The Bay Grill', 'The Kitchen Drama', 'Aroma'],
  tips=[
    ('Order a little before the rush', 'Lunch and dinner peak hours are busy for restaurants. Ordering a bit earlier helps your biryani reach you sooner.'),
    ('Ordering for a group?', 'Tell us how many people you are ordering for and the restaurant. We confirm your order with you before we pick up.'),
    ('Add your extras', 'Want extra raita, gravy, an egg or a sweet? Mention it in your WhatsApp message and we will pass it on.'),
    ('Know our hours', 'We deliver every day from 11:00 am to 3:30 pm and from 6:00 pm to 10:00 pm.'),
  ],
  faq=[
    ('Where can I order biryani for delivery in Tirupur?', 'With Groods you can order biryani from Hotel Sri Surya, Chettiar Kadai, Sasi Briyani Hotel, Dindigul Sri Alagappa Briyani, Dindigul Venu Briyani, The Biryani Theory, Junior Kuppanna, Padayappa Chettinad Hotel and other restaurants across Tirupur. Message us on WhatsApp or call 90 921 621 70.'),
    ('Can I order biryani from a restaurant that is not on this list?', 'Yes. Tell us the restaurant and the dishes and we will pick it up for you from anywhere in Tirupur.'),
    ('How do I pay for my biryani order?', 'You can pay online or pay on delivery.'),
  ],
)

def blog():
    P = POST; url = SITE + P['path']
    wa = WA + quote('Hi Groods, I would like to order biryani.')
    trail = [('Home', '/'), ('Food delivery', '/food-delivery-tirupur/'), ('Biryani delivery in Tirupur', P['path'])]
    lds = [
      {"@context":"https://schema.org","@type":"Article","headline":re.sub('<[^>]+>','',P['h1']),"description":P['desc'],
       "url":url,"mainEntityOfPage":url,"datePublished":P['published'],"dateModified":P['modified'],"inLanguage":"en-IN",
       "image":f"{SITE}/assets/rider-food.webp",
       "author":{"@type":"Organization","name":"Groods","url":f"{SITE}/"},
       "publisher":{"@type":"Organization","name":"Groods","logo":{"@type":"ImageObject","url":f"{SITE}/assets/groods-logo.svg"}},
       "about":{"@type":"Thing","name":"Biryani delivery in Tirupur"},"spatialCoverage":CITY},
      crumb_ld(trail), faq_ld(P['faq'])]
    picks = '\n'.join(f'''    <div class="pick rv">
      <span class="pick-n">{i}</span>
      <div>
        <h2><a href="{PAGE_URL[n]}">{html.escape(n)}</a></h2>
        <p>{html.escape(d)}</p>
        <a class="btn btn-wa" href="{PARTNER_URL[n]}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>Order from {html.escape(n)}</a>
      </div>
    </div>''' for i,(n,d) in enumerate(P['picks'], 1))
    more = ''.join(f'<li><a href="{PAGE_URL[n]}">{n}</a></li>' for n in P['more'])
    tips = '\n'.join(f'        <li><span class="tick"><svg><use href="#i-check"/></svg></span><div><b>{html.escape(b)}</b><span>{html.escape(t)}</span></div></li>' for b,t in P['tips'])
    main = f'''<section class="hero post-hero">
  <div class="wrap post">
    {crumbs(trail)}
    <span class="eyebrow">Food guide · <time datetime="{P['published']}">11 Nov 2026</time></span>
    <h1>{P["h1"]}</h1>
    <p class="lead">{html.escape(P["lead"])}</p>
    <div class="cta-row" id="heroCta">
      <a class="btn btn-wa btn-lg" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>Order biryani on WhatsApp</a>
      <a class="btn btn-call btn-lg" href="tel:+919092162170"><svg><use href="#i-phone"/></svg>Call 90 921 621 70</a>
    </div>
  </div>
</section>

<article class="sec" id="about" style="padding-top:24px">
  <div class="wrap post">
{picks}

    <div class="post-block rv">
      <h2>More restaurants you can order from</h2>
      <p>Want meals, grills or something else with your biryani? Groods also delivers from these Tirupur restaurants:</p>
      <ul class="tags">{more}</ul>
      <p>Not on the list? Tell us any restaurant in Tirupur and we will pick it up. See all our <a href="/food-delivery-tirupur/">food delivery in Tirupur</a>.</p>
    </div>

    <div class="post-block rv">
      <h2>Tips for ordering biryani for delivery</h2>
      <ul class="points">
{tips}
      </ul>
    </div>
  </div>
</article>

{faq_section('Biryani delivery in Tirupur: FAQs', P['faq'])}'''
    return shell(title=P['title'], desc=P['desc'], url=url, img='rider-food.webp', w=373, h=543, lds=lds, wa=wa, main=main, og_type='article')

for k, s in SERVICES.items():
    d = os.path.join(ROOT, s['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page(k))
    print('wrote', s['slug'])
d = os.path.join(ROOT, POST['path'].strip('/')); os.makedirs(d, exist_ok=True)
open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(blog())
print('wrote', POST['path'])

# ---------- restaurant pages ----------
VENU = 'Dindigul Venu Briyani'
ALAGAPPA = 'Dindigul Sri Alagappa Briyani'
ALSO = {'Sasi Briyani Hotel': 'Sasi Biryani Hotel', 'Dindigul Sri Alagappa Briyani': 'Dindigul Sri Alagappa Biryani'}  # common alternate spelling people search

def pcard(x, indent='      '):
    return (f'''{indent}<li class="pcard"><a class="p-link" href="/restaurants/{x['slug']}/"><img src="{x['img']}" width="480" height="360" alt="{x['name']}, Tirupur" loading="lazy"><h4>{x['name']}</h4></a>'''
            f'''<a class="p-cta" href="{x['wa']}" target="_blank" rel="noopener" data-label="{x['name']}" aria-label="Order from {x['name']} on WhatsApp"><svg aria-hidden="true"><use href="#i-wa"/></svg>Order now</a></li>''')

# Per-restaurant details so each page has its own content (not just a swapped name).
# Keys: style = what kind of food (one short phrase), dishes = popular orders (list),
#       note = one sentence unique to this restaurant. Only fill in what is TRUE;
#       a restaurant with no entry gets a plainer page. Edit here, then rebuild.
INFO = {
    VENU: dict(style='Dindigul-style biryani', area='Gandhi Nagar', where='Gandhi Nagar, Avinashi Road',
        dishes=['Mutton Biryani', 'Chicken Biryani', 'Plain Mutton Biryani', 'Mutton Sukka', 'Chicken 65', 'Pepper Chicken'],
        seo_title='Venu Biryani Delivery in Tirupur | Order Online – Groods',
        seo_desc='Order Dindigul Venu Briyani from Gandhi Nagar, Tirupur on WhatsApp. Mutton biryani, chicken biryani and mutton sukka delivered by Groods.'),
    'Aroma': dict(style='North and South Indian food, paneer dishes and thalis', area='Valipalayam', where='Kumaran Road, Valipalayam',
        dishes=['Golden Fry Baby Corn', 'Ginger Garlic Paneer', 'Paneer Manchurian', 'Malai Kofta', 'Punjabi Malai Paneer', 'Tandoori rotis and parathas', 'South and North Indian thalis']),
    'Hotel Maniam Classic': dict(style='Tamil non-veg dishes and parotta', area='Valipalayam', where='Kumaran Road, Valipalayam',
        dishes=['Nattu Kozhi Varuval', 'Mutton Satti Soru', 'Mutton Chettinad', 'Chicken Varutha Kari with Bun Parotta', 'Crab Soup', 'Kalmi Kebab']),
    'Hotel New Mohan': dict(style='parotta and chicken gravy dishes', area='Karuvampalayam', where='Mangalam Road, Karuvampalayam',
        dishes=['Bucket Chicken Gravy', 'Kothu Parotta', 'Special Egg Parotta', 'Bun Parotta', 'Chilli Chicken', 'Pepper Chicken Leg']),
    'The Kitchen Drama': dict(style='chicken dishes, kari dosa and parotta', area='Valipalayam', where='Kumaran Road and Park Road, Valipalayam',
        dishes=['Tirupur Chicken', 'Honey Chicken', 'Chicken Kari Dosa', 'Mutton Kari Dosa', 'Nool Parotta', 'Chicken Stuffed Paratha']),
    'Sasi Briyani Hotel': dict(style='biryani and parotta', area='Ram Nagar', where='Ram Nagar',
        dishes=['Mutton Biryani', 'Chicken Biryani', 'Bun Parotta', 'Ceylon Parotta', 'Egg Veechu Parotta', 'Chicken Lollipop']),
    'Chettiar Kadai': dict(style='chicken dishes and parotta', area='Kannipiran Colony', where='Kannipiran Colony, near Binny Compound',
        dishes=['Chicken Dynamite', 'Japan Chicken', 'Hot Pepper Chicken', 'Bangalore Chicken', 'Bun Parotta', 'Ghee Rice with Chicken Thokku']),
    'Junior Kuppanna': dict(style='biryani and non-veg meals', area='College Road', where='College Road and Palladam-Mangalam Road',
        dishes=['Mutton Biryani', 'Vazha Ilai Chicken Biryani', 'Non-Veg Meals', 'Chicken Pallipalayam', 'Mutton Chukka', 'Japan Chicken', 'Attukal Soup']),
    'Dindigul Sri Alagappa Briyani': dict(style='biryani and chicken starters', area='Velampalayam', where='Velampalayam, P.N. Road',
        dishes=['Mutton Biryani', 'Chicken Biryani', 'Chicken 777', 'Chicken Lollipop', 'Chettinadu Chicken', 'Elaneer Payasam'],
        seo_title='Alagappa Biryani Delivery in Tirupur: Order Online | Groods',
        seo_desc='Order Dindigul Sri Alagappa Biryani / Briyani online in Tirupur: Mutton Biryani, Chicken Biryani, Chicken 777. Home delivery from Velampalayam. WhatsApp 90921 62170.'),
    'Udumalai Mess': dict(style='non-veg meals and fry dishes', area='Odakkadu', where='Stanes Road, Odakkadu',
        dishes=['Non-Veg Meals', 'Mutton Fry', 'Mutton Thokku', 'Fish Fry', 'Hot Pepper Chicken', 'Chilli Chicken']),
    'The Biryani Theory': dict(style='biryani', area='Vasantham Nagar', where='Vasantham Nagar',
        dishes=['Dindigul Chicken Biryani', 'Ambur Chicken Biryani', 'Mutton Biryani', 'Chicken Chukka', 'Boneless Chicken 65', 'Bread Halwa']),
    'The Bay Grill': dict(style='grills, shawarma and biryani', area='Bungalow Stop', where='Bungalow Stop, Avinashi Road',
        dishes=['Grilled Chicken 20-20', 'Pepper Grill Chicken', 'Lemon Chicken Shawarma', 'Kerala Chicken Biryani', 'Kerala Mutton Biryani', 'Chicken Pollichathu', 'Prawns Tawa Fry']),
    'Padayappa Chettinad Hotel': dict(style='Chettinad-style non-veg dishes', area='Valipalayam', where='Valipalayam',
        dishes=['Padayappa Special Chicken', 'Mutton Sukka', 'Chicken Curry Dosa', 'Ghee Parotta', 'Egg Kudal', 'Non-Veg Meals']),
    'Qasr Laban': dict(style='desserts and Arabic dishes', area='Padmavathi Puram', where='SAP Theatre Junction, Padmavathi Puram',
        dishes=['Pistachio Nutella Salankatia', 'Cheese Bomb', 'Kabsa', 'Pistachio Qashtuta', 'Kinder Heba Cake', 'Pistachio Koushri']),
}

SANDWICH_MENU = {
    'Savoury sandwiches': [
        ('Chicken Mayonnaise Cheese Sandwich', 'Toasted bread gives way to creamy chicken mayo and melted cheese. Our first pick for lunch.'),
        ('Paneer Sandwich', 'Soft paneer and fresh vegetables make a mild, savoury filling.'),
        ('Chicken Tikka Sandwich', 'Spiced chicken and crunchy vegetables for a little bite with every mouthful.'),
        ('Chicken Peri Peri Sandwich', 'Choose this one for a sharper chilli kick.'),
        ('Chicken Sandwich', 'The classic chicken option. Try it with Masala Fries if you want the spice on the side.'),
    ],
    'Sweet favourites': [
        ('Chocolate Banana Sandwich', 'Soft slices of banana tucked into a layer of chocolate. Our pick for a sweet finish.'),
        ('Chocolate Sandwich', 'Skip the fruit and go straight for chocolate between two slices of bread.'),
        ('Chocolate Banana Dates Sandwich', 'Dates add a little chew and a deeper sweetness to the banana filling.'),
        ('Brownie with Vanilla Ice Cream', 'A rich chocolate brownie with a scoop of cool vanilla ice cream.'),
        ('Nuts Chocolate Sandwich', 'For a bit of crunch, choose nuts with chocolate instead of the softer banana filling.'),
    ],
    'Snacks and sides': [
        ('Masala Fries', 'Golden fries tossed in spices. Put a portion in the middle of the table to share.'),
        ('Egg Podimas Toast', 'Crumbled, seasoned eggs on toast for a savoury tea break.'),
        ('Maggi Masala Sandwich', 'Masala noodles tucked into bread for a twist on an after-school favourite.'),
        ('Sweet Corn Chilli Sandwich', 'Sweet kernels and a hit of chilli in the same bite.'),
        ('Boiled Egg Masala Sandwich', 'Boiled eggs with masala for a filling savoury snack between meetings.'),
    ],
}

SANDWICH_FAQ = [
    ('How do I order Sandwich 99 online in Tirupur?', 'Tap Order on WhatsApp or call Groods on 90 921 621 70. Tell us what you’d like and where to deliver it. We’ll check availability with Sandwich 99 and confirm your order with you before pickup.'),
    ('Where is Sandwich 99 in Tiruppur?', 'The shop is at 30, Court Street, TS Puram, Valipalayam, Tiruppur 641601, near Murugan Temple. Some listings use Kannipiran Colony or Rathinasabapathy Puram for the same shop.'),
    ('What is Sandwich 99 famous for?', 'Try the Chocolate Banana Sandwich for something sweet or the Chicken Mayonnaise Cheese Sandwich for a savoury lunch. The Paneer Sandwich and Masala Fries are two more favourites.'),
    ('Which chicken sandwich should I try?', 'Start with the classic Chicken Sandwich for a simple lunch. Choose Chicken Mayonnaise Cheese for a creamy filling, Chicken Tikka for spiced chicken with vegetables or Chicken Peri Peri for chilli heat.'),
    ('Which chocolate sandwich should I order from Sandwich 99?', 'Try Chocolate Banana if you like soft fruit with chocolate. Choose Nuts Chocolate for crunch, or the plain Chocolate Sandwich if you prefer just the chocolate filling.'),
    ('What vegetarian sandwiches can I order?', 'Try Paneer, Paneer Tikka, Sweet Corn Chilli or Sweet Corn Chips. For something sweet, ask for a Chocolate Banana Sandwich.'),
    ('Can I order pasta, shakes and sandwiches together?', 'Yes. Send the whole order in one WhatsApp message. Ask us to check what’s available, including white sauce pasta, shakes and sides.'),
    ('Can I order evening snacks from Sandwich 99 in Tirupur?', 'Yes. Groods takes evening deliveries from 6 pm to 10 pm, subject to the shop’s hours and availability. Try Egg Podimas Toast with Masala Fries or a Chocolate Banana Sandwich.'),
    ('Can I order sandwiches for an office lunch in Tirupur?', 'Yes. Send the sandwich choices and quantities for your team in one WhatsApp message, along with the office location and preferred lunch time. Groods will check availability and confirm the delivery time with you.'),
    ('Does Groods deliver Sandwich 99 to my area?', 'Send your neighbourhood or a nearby landmark on WhatsApp. We’ll confirm whether we can deliver from Court Street to your home or office before you place the order.'),
    ('Can I request something missing from the menu highlights?', 'Yes. Tell us the dish you have in mind. We’ll check with Sandwich 99 on Court Street before confirming your order.'),
]

def sandwich_page(r, url, trail, lds):
    name, wa = r['name'], r['wa']
    cover = 'partners/sandwich-99-grilled-sandwiches.webp'
    desc = 'Order Sandwich 99 in Tirupur on WhatsApp. Groods delivers chicken sandwiches, chocolate banana sandwiches and evening snacks from Court Street.'
    restaurant = {
        '@type': 'Restaurant', '@id': url + '#restaurant', 'name': name, 'alternateName': SPELL[name],
        'logo': SITE + r['img'], 'servesCuisine': ['Sandwiches', 'Fast food', 'Desserts'],
        'address': {'@type': 'PostalAddress', 'streetAddress': '30, Court Street, TS Puram, Valipalayam',
                    'addressLocality': 'Tiruppur', 'addressRegion': 'Tamil Nadu', 'postalCode': '641601', 'addressCountry': 'IN'},
        'hasMenu': {'@type': 'Menu', 'name': 'Sandwich 99 menu highlights', 'url': url + '#menu',
                    'hasMenuSection': []},
    }
    lds[0]['description'] = desc
    lds[0]['potentialAction']['location'] = restaurant
    sections = []
    for category, dishes in SANDWICH_MENU.items():
        restaurant['hasMenu']['hasMenuSection'].append({
            '@type': 'MenuSection', 'name': category,
            'hasMenuItem': [{'@type': 'MenuItem', 'name': dish, 'description': note} for dish, note in dishes]})
        rows = '\n'.join(f'''          <li>
            <span aria-hidden="true">{i:02}</span>
            <div><h4>{html.escape(dish)}</h4><p>{html.escape(note)}</p></div>
          </li>''' for i, (dish, note) in enumerate(dishes, 1))
        sections.append(f'''      <div class="menu-column rv">
        <h3>{html.escape(category)}</h3>
        <ol>
{rows}
        </ol>
      </div>''')
    menu = '\n'.join(sections)
    order = f'<a class="btn btn-wa btn-lg" href="{wa}" target="_blank" rel="noopener" data-label="{name}"><svg aria-hidden="true"><use href="#i-wa"/></svg>Order on WhatsApp</a>'
    main = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(trail)}
      <span class="eyebrow">Court Street · Valipalayam</span>
      <h1>Sandwich 99 <em>home delivery in Tirupur</em></h1>
      <p class="lead">A Chicken Mayo Cheese Sandwich for lunch or a Chocolate Banana Sandwich to share? Order on WhatsApp and Groods will deliver from Court Street to your home or office.</p>
      <div class="cta-row" id="heroCta">
        {order}
        <a class="menu-jump" href="#menu">See menu picks <svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
      </div>
      <p class="order-note">We’ll confirm your order with you on WhatsApp.</p>
    </div>
    <div class="hero-art rest-art">
      <img src="/assets/{cover}" width="1448" height="1086" fetchpriority="high" alt="Illustration of a grilled chicken and cheese sandwich, masala fries and a chocolate banana sandwich">
    </div>
  </div>
</section>

<section class="sec" id="menu" aria-labelledby="menu-title">
  <div class="wrap">
    <div class="sec-head rv">
      <span class="eyebrow">Groods’ top picks</span>
      <h2 id="menu-title">What to order from Sandwich 99</h2>
      <p>At this Court Street sandwich shop, even dessert comes between two slices of bread. Here’s where we’d start.</p>
    </div>
    <div class="menu-columns">
{menu}
    </div>
  </div>
</section>

<section class="sec" id="pairings">
  <div class="wrap pairing-layout">
    <div class="sec-head rv">
      <span class="eyebrow">Groods’ suggested pairings</span>
      <h2>Office lunches and evening snacks in Tirupur</h2>
      <p>For a team lunch, mix paneer and chicken sandwiches with fries to share. For an evening snack, try a spicy toastie followed by something sweet.</p>
      <p class="delivery-hours"><strong>Groods delivery hours</strong><br>Lunch · 11 am to 3:30 pm<br>Evening · 6 pm to 10 pm</p>
      <p>We’ll check availability with Sandwich 99 when you order.</p>
    </div>
    <dl class="rv">
      <dt>First time at Sandwich 99</dt><dd>Chicken Mayo Cheese Sandwich and Masala Fries</dd>
      <dt>Vegetarian lunch</dt><dd>Paneer Tikka Sandwich and Sweet Corn Sandwich</dd>
      <dt>Something spicy</dt><dd>Chicken Peri Peri Sandwich and a chilled Lemon Soda</dd>
      <dt>Tea break</dt><dd>Egg Podimas Toast and Masala Fries</dd>
      <dt>A different kind of toastie</dt><dd>Maggi Masala Sandwich and Sweet Corn Chilli Sandwich</dd>
      <dt>For banana lovers</dt><dd>Chocolate Banana Sandwich and a Banana Shake</dd>
      <dt>Dessert to share</dt><dd>Chocolate Sandwich and a Brownie with Vanilla Ice Cream</dd>
    </dl>
  </div>
</section>

<section class="sec" id="about">
  <div class="wrap order-layout">
    <div class="rv">
      <h2>From Court Street to your door</h2>
      <p>For sandwich delivery in Tirupur, send Groods your Sandwich 99 order on WhatsApp. Typing Sandwich99 as one word is fine too, and so is 99 Sandwich. We’ll check what’s available and wait for your go-ahead before pickup.</p>
      <div class="cta-row">{order}<a class="call-link" href="tel:+919092162170">Call Groods</a></div>
    </div>
    <div class="rv" lang="ta">
      <h2>திருப்பூர் சாண்ட்விச் 99 ஹோம் டெலிவரி</h2>
      <p>அலுவலகத்தில் மதிய உணவுக்கு சிக்கன் மயோ சீஸ் சாண்ட்விச் வேண்டுமா? மாலை நேர ஸ்நாக்ஸுக்கு சாக்லேட் பனானா சாண்ட்விச் அல்லது மசாலா ஃப்ரைஸ் வேண்டுமா? திருப்பூர் கோர்ட் ஸ்ட்ரீட்டில் உள்ள சாண்ட்விச் 99 கடையிலிருந்து உங்கள் வீட்டிற்கோ அலுவலகத்திற்கோ Groods மூலம் ஆர்டர் செய்யலாம்.</p>
      <p>நீங்கள் உறுதி செய்த பிறகு உணவை வாங்கி வந்து தருவோம்.</p>
    </div>
  </div>
</section>

{faq_section('Sandwich 99 delivery in Tirupur', SANDWICH_FAQ)}

<nav class="wrap explore" aria-label="More from Groods">
  <a href="/restaurants/">All restaurants in Tirupur</a>
  <a href="/food-delivery-tirupur/">Food delivery in Tirupur</a>
</nav>'''
    return shell(title='Sandwich 99 Tirupur – Menu & Online Delivery | Groods', desc=desc,
                 url=url, img=cover, w=1448, h=1086, lds=lds, wa=wa, main=main, order_context=True,
                 social_title='Order Sandwich 99 in Tirupur on WhatsApp | Groods',
                 styles='\n<link rel="stylesheet" href="/assets/sandwich-99.css?v=2">')

def restaurant_highlights(r, url, service, filename, street, postcode, cuisines, data=None):
    """Render the same dishes in the visible menu and Restaurant structured data."""
    if data is None:
        with open(os.path.join(ROOT, 'tools', filename), encoding='utf-8') as f:
            data = json.load(f)
    name, wa = r['name'], r['wa']
    menu = {'@type':'Menu', 'name':name+' menu highlights', 'url':url+'#menu', 'hasMenuSection':[]}
    service['potentialAction']['location'] = {
        '@type':'Restaurant', '@id':url+'#restaurant', 'name':name, 'alternateName':SPELL[name],
        'image':SITE+r['img'], 'servesCuisine':cuisines,
        'address':{'@type':'PostalAddress', 'streetAddress':street,
                   'addressLocality':'Tiruppur', 'addressRegion':'Tamil Nadu', **({'postalCode':postcode} if postcode else {}), 'addressCountry':'IN'},
        'hasMenu':menu,
    }
    groups = []
    for category, dishes in data['menu'].items():
        menu['hasMenuSection'].append({
            '@type':'MenuSection', 'name':category,
            'hasMenuItem':[{'@type':'MenuItem', 'name':dish, 'description':note} for dish, note in dishes]})
        rows = '\n'.join(f'            <li><h4>{html.escape(dish)}</h4><p>{html.escape(note)}</p></li>'
                         for dish, note in dishes)
        groups.append(f'''        <details class="course"{' open' if not groups else ''}>
          <summary><h3>{html.escape(category)}</h3></summary>
          <ul>
{rows}
          </ul>
        </details>''')
    courses = '\n'.join(groups)
    pairs = '\n'.join(f'      <div><dt>{html.escape(label)}</dt><dd>{html.escape(dishes)}</dd></div>'
                      for label, dishes in data['pairings'])
    order = f'<a class="btn btn-wa btn-lg" href="{wa}" target="_blank" rel="noopener" data-label="{name}"><svg aria-hidden="true"><use href="#i-wa"/></svg>Order on WhatsApp</a>'
    return data, courses, pairs, order

def four_monkeys_page(r, url, trail, service):
    wa = r['wa']
    cover = 'partners/four-monkeys-kongu-lunch.webp'
    dessert = 'partners/four-monkeys-elaneer-payasam.webp'
    desc = 'Order Four Monkeys in Tirupur on WhatsApp with Groods. Try Dynamite Chicken, Japan Chicken, Arisi Paruppu Sadam and Elaneer Payasam from College Road.'
    service['description'] = desc
    data, courses, pairs, order = restaurant_highlights(
        r, url, service, 'four_monkeys.json', 'Prime Plaza, College Road', '641602',
        ['Kongu Nadu', 'South Indian', 'Chinese'])
    faq = data['faq']
    main = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(trail)}
      <span class="eyebrow">Prime Plaza · College Road</span>
      <h1>Four Monkeys <em>home delivery in Tirupur</em></h1>
      <p class="lead">A plate of Arisi Paruppu Sadam, a side of Dynamite Chicken and a bowl of Elaneer Payasam. Send Groods your favourites and we’ll bring them to your home or office.</p>
      <div class="cta-row" id="heroCta">
        {order}
        <a class="jump" href="#menu">Explore the menu <svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
      </div>
      <p class="note">We’ll check what’s available and confirm your order on WhatsApp.</p>
    </div>
    <div class="hero-art rest-art">
      <img src="/assets/{cover}" width="1200" height="900" fetchpriority="high" alt="Illustration of Arisi Paruppu Sadam and Dynamite Chicken on a banana leaf, with Japan Chicken and Elaneer Payasam">
    </div>
  </div>
</section>

<section class="sec" id="menu" aria-labelledby="menu-title">
  <div class="wrap split">
    <div class="intro">
      <span class="eyebrow">Groods’ top picks</span>
      <h2 id="menu-title">What to order at Four Monkeys</h2>
      <p>For a first taste of this College Road kitchen, start with the Kongu classic <strong>Arisi Paruppu Sadam</strong>. The soft rice and lentils make a good base for a bolder side.</p>
      <p>Sharing starters? Pair the creamy <strong>Japan Chicken</strong> with <strong>Chicken Ghee Podi</strong>. For a vegetarian table, try Paneer Dynamite and Mushroom Pallipalayam Gravy.</p>
      <a class="jump" href="#pairings">See our meal pairings <svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
    </div>
    <div class="courses">
{courses}
      <p class="note">These are menu highlights. Groods checks what’s available when you order.</p>
    </div>
  </div>
</section>

<section class="wrap dessert" id="dessert">
  <img src="/assets/{dessert}" loading="lazy" width="920" height="690" alt="Illustration of tender coconut payasam with pieces of young coconut">
  <div>
    <span class="kicker">Our dessert pick</span>
    <h2>Elaneer Payasam</h2>
    <p>After a peppery chicken starter, save a little room for the soft pieces of tender coconut in this creamy payasam.</p>
    <p>Just here for dessert? Ask Groods about Elaneer Payasam delivery from Four Monkeys today.</p>
    {order}
  </div>
</section>

<section class="sec" id="pairings">
  <div class="wrap">
    <div class="sec-head">
      <span class="eyebrow">Meal ideas</span>
      <h2>What goes well together?</h2>
      <p>Pick a pairing for a quick office lunch, a family dinner or a few starters to share. These are suggestions from Groods.</p>
    </div>
    <dl class="pairs">
{pairs}
    </dl>
  </div>
</section>

<section class="sec" id="pickup">
  <div class="wrap">
    <div class="pickup-grid">
      <img src="{r['img']}" width="480" height="360" loading="lazy" alt="The illuminated Four Monkeys entrance on College Road in Tirupur">
      <div>
        <span class="eyebrow">College Road pickup</span>
        <h2>From Prime Plaza to your door</h2>
        <p>Order from Four Monkeys Dine In at Prime Plaza, College Road, Tiruppur. You may know it as 4 Monkeys. Message Groods with your dishes and location. We’ll confirm your order with you before pickup.</p>
        <p><strong>Groods delivery hours</strong><br>11 am to 3:30 pm and 6 pm to 10 pm daily</p>
        <p class="note">Pickup depends on the restaurant’s hours and dish availability.</p>
        <div class="cta-row">{order}<a class="jump" href="tel:+919092162170"><svg aria-hidden="true"><use href="#i-phone"/></svg>Call Groods</a></div>
      </div>
    </div>
    <div class="tamil" lang="ta">
      <h2>திருப்பூர் ஃபோர் மங்கீஸ் ஹோம் டெலிவரி</h2>
      <p>மதிய உணவுக்கு அரிசி பருப்பு சாதத்துடன் டைனமைட் சிக்கன் வேண்டுமா? இரவு உணவுக்கு நூல் பரோட்டாவுடன் சிக்கன் கிரேவி, கடைசியாக இளநீர் பாயாசம் என உங்களுக்குப் பிடித்த உணவுகளைத் தேர்வு செய்யுங்கள்.</p>
      <p>திருப்பூர் காலேஜ் ரோட்டில் உள்ள ஃபோர் மங்கீஸ் உணவகத்திலிருந்து ஜப்பான் சிக்கன், நெய் பொடி சிக்கன், பள்ளிபாளையம் சிக்கன், மட்டன் மசாலா ரைஸ், பன்னீர் டைனமைட் ஆகியவற்றையும் ஆர்டர் செய்யலாம். Groods எண்ணுக்கு WhatsApp மூலம் செய்தி அனுப்புங்கள். உங்கள் வீட்டிற்கோ அலுவலகத்திற்கோ உணவைக் கொண்டு வந்து தருகிறோம்.</p>
    </div>
  </div>
</section>

{faq_section('Four Monkeys delivery in Tirupur', faq)}

<nav class="wrap related" aria-label="Explore more in Tirupur">
  <a href="/restaurants/">All restaurants</a>
  <a href="/biryani-delivery-tirupur/">Tirupur biryani guide</a>
  <a href="/food-delivery-tirupur/">Food delivery in Tirupur</a>
</nav>'''
    return shell(title='Four Monkeys Tirupur – Menu & Online Delivery | Groods', desc=desc,
                 url=url, img=cover, w=1200, h=900, lds=[service, crumb_ld(trail), faq_ld(faq)],
                 wa=wa, main=main, order_context=True,
                 nav_links=[('#menu','Menu'),('#dessert','Dessert'),('#pairings','Meal ideas'),('#pickup','How to order'),('#faq','FAQ')],
                 social_title='Order Four Monkeys from College Road, Tirupur | Groods',
                 styles='\n<link rel="stylesheet" href="/assets/four-monkeys.css?v=1">')

def sri_surya_page(r, url, trail, service):
    cover = 'partners/sri-surya-bun-parotta-hero.webp'
    cover_alt = 'Two fluffy, golden Bun Parottas on a banana leaf with chicken gravy on the side'
    lunch = 'partners/sri-surya-sunday-lunch.webp'
    title = 'Hotel Sri Surya, Avinashi Road: Delivery in Tirupur | Groods'
    desc = 'Hotel Sri Surya (Avinashi Road) home delivery in Tirupur: Bun Parotta, Mutton Biryani, Chicken Biryani. Order on WhatsApp or call 90921 62170.'
    service['description'] = 'Order Hotel Sri Surya in Tirupur on WhatsApp. Get Bun Parotta, Chicken Biryani, Mutton Chukka and Elaneer Payasam delivered by Groods.'
    data, courses, pairs, order = restaurant_highlights(
        r, url, service, 'sri_surya.json',
        'Nataraj Ginning Factory Mill Complex, Bungalow Stop, Avinashi - Tiruppur Road, opposite RK Residency Hotel, Murungapalayam, Odakkadu',
        '641602', ['Tamil', 'South Indian'])
    faq = data['faq']
    restaurant = service['potentialAction']['location']
    restaurant['logo'] = SITE + r['img']
    service['mainEntityOfPage'] = {
        '@type':'WebPage', '@id':url+'#webpage', 'url':url,
        'name':'Hotel Sri Surya Tirupur – Menu & Online Delivery | Groods',
        'alternativeHeadline':title, 'description':desc,
        'inLanguage':['en-IN', 'ta-IN'], 'about':{'@id':restaurant['@id']},
        'primaryImageOfPage':{'@type':'ImageObject', 'contentUrl':SITE+'/assets/'+cover,
                              'width':1200, 'height':900, 'caption':cover_alt},
        'image':[SITE+'/assets/'+cover, SITE+'/assets/'+lunch],
        'mentions':{
            '@type':'ItemList', 'url':url+'#pairings',
            'name':'Groods meal ideas for Hotel Sri Surya in Tirupur',
            'numberOfItems':len(data['pairings']),
            'itemListElement':[
                {'@type':'ListItem', 'position':i, 'name':label, 'description':dishes}
                for i, (label, dishes) in enumerate(data['pairings'], 1)]
        }
    }
    main = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(trail)}
      <span class="eyebrow">Avinashi Road · Bungalow Stop</span>
      <h1>Hotel Sri Surya <em>home delivery in Tirupur</em></h1>
      <p class="lead">Bun Parotta with chicken gravy tonight? Or Mutton Biryani and a bowl of Elaneer Payasam for Sunday lunch? Order on WhatsApp and Groods will bring it to your door.</p>
      <div class="cta-row" id="heroCta">
        {order}
        <a class="jump" href="#menu">Explore the menu <svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
      </div>
      <p class="note">We’ll check what’s available and confirm your order on WhatsApp.</p>
    </div>
    <div class="hero-art rest-art">
      <img src="/assets/{cover}" width="1200" height="900" fetchpriority="high" alt="{html.escape(cover_alt)}">
    </div>
  </div>
</section>

<section class="sec" id="menu" aria-labelledby="menu-title">
  <div class="wrap split">
    <div class="intro">
      <span class="eyebrow">A familiar taste of Tirupur</span>
      <h2 id="menu-title">Start with the Bun Parotta</h2>
      <p>Pull apart the flaky layers, dip a golden edge in <strong>Chicken Gravy</strong> and save the soft middle for the last spoonful. That’s our favourite way to start dinner at Sri Surya.</p>
      <p>Prefer something with a little crunch? Add <strong>Mutton Kola Urundai</strong> to share while the parotta is still warm.</p>
      <a class="jump" href="#pairings">See our meal pairings <svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
    </div>
    <div class="courses">
      <h3 class="menu-heading">Hotel Sri Surya menu highlights</h3>
{courses}
      <p class="note">Lunch and dinner options can differ. Groods checks what’s available when you order.</p>
    </div>
  </div>
</section>

<section class="wrap dessert" id="lunch">
  <img src="/assets/{lunch}" loading="lazy" width="1200" height="900" alt="Mutton biryani on a banana leaf with two Mutton Kola Urundai, a boiled egg and gravy">
  <div>
    <span class="kicker">Sunday lunch at home</span>
    <h2>Mutton Biryani with a side of chukka</h2>
    <p>Start with a spoonful of the fragrant rice, then try it with a piece of dry-roasted mutton. For a family lunch, add Chicken Biryani and pass a plate of kola urundai around the table.</p>
    {order}
  </div>
</section>

<section class="sec" id="pairings">
  <div class="wrap">
    <div class="sec-head">
      <span class="eyebrow">Meal ideas</span>
      <h2>What goes well together?</h2>
      <p>Try one of these nine pairings from Groods or pick individual dishes for your table.</p>
    </div>
    <dl class="pairs">
{pairs}
    </dl>
    <div class="extras">
      <div>
        <span class="kicker">Just the sides</span>
        <h2>Rice ready at home? Let us bring the sides.</h2>
        <p>Mix Pichipotta Nattu Kozhi into hot rice or spoon Chicken Gravy over it with a little Mutton Chukka on the side. Ask Groods which sides and gravies are available separately today.</p>
      </div>
      <div>
        <span class="kicker">A sweet finish</span>
        <h2>Save room for Elaneer Payasam</h2>
        <p>After a peppery meal, the mild sweetness of tender coconut makes a welcome change. Scoop up a few soft pieces of coconut with each spoonful of creamy payasam.</p>
      </div>
    </div>
  </div>
</section>

<section class="sec" id="pickup">
  <div class="wrap">
    <div class="pickup-grid">
      <img src="{r['img']}" width="480" height="360" loading="lazy" alt="Hotel Sri Surya’s red rooster logo with the words Since 1986">
      <div>
        <span class="eyebrow">Bungalow Stop pickup</span>
        <h2>From Avinashi Road to your door</h2>
        <p>Groods picks up from Hotel Sri Surya at Bungalow Stop: Nataraj Ginning Factory Mill Complex, Avinashi–Tiruppur Road, opposite RK Residency Hotel, Murungapalayam, Odakkadu, Tiruppur 641602. Many people just call it Hotel Surya or Surya Hotel.</p>
        <p>Order by WhatsApp or phone for delivery to your home or office. We’ll check your order with Sri Surya and confirm it with you before pickup.</p>
        <p><strong>Groods delivery hours</strong><br>11 am to 3:30 pm and 6 pm to 10 pm daily</p>
        <div class="cta-row">{order}<a class="jump" href="tel:+919092162170"><svg aria-hidden="true"><use href="#i-phone"/></svg>Call Groods</a></div>
      </div>
    </div>
    <div class="tamil" lang="ta">
      <h2>திருப்பூர் ஸ்ரீ சூர்யா ஹோட்டல் ஹோம் டெலிவரி</h2>
      <p>திருப்பூர் அவிநாசி ரோட்டில் உள்ள ஸ்ரீ சூர்யா ஹோட்டலிலிருந்து உங்களுக்குப் பிடித்த உணவுகளை Groods மூலம் வீட்டிற்கே ஆர்டர் செய்யலாம். மதிய உணவுக்கு மட்டன் பிரியாணியுடன் மட்டன் சுக்கா, இரவுக்கு பன் பரோட்டாவுடன் சிக்கன் கிரேவி, இனிப்புக்கு இளநீர் பாயாசம் என உங்கள் விருப்பப்படி தேர்வு செய்யுங்கள்.</p>
      <p>வீட்டில் சாதம் தயாராக இருக்கிறதா? பிச்சுப்போட்ட நாட்டுக்கோழி, பெப்பர் சிக்கன் போன்ற சைடு டிஷ்களை மட்டும் கூட ஆர்டர் செய்யலாம். Groods எண்ணுக்கு WhatsApp மூலம் செய்தி அனுப்புங்கள். உங்கள் வீட்டிற்கோ அலுவலகத்திற்கோ உணவைக் கொண்டு வந்து தருகிறோம்.</p>
    </div>
  </div>
</section>

{faq_section('Hotel Sri Surya delivery in Tirupur', faq)}

<nav class="wrap related" aria-label="Explore more in Tirupur">
  <a href="/restaurants/">All restaurants</a>
  <a href="/biryani-delivery-tirupur/">Tirupur biryani guide</a>
  <a href="/food-delivery-tirupur/">Food delivery in Tirupur</a>
</nav>'''
    return shell(title=title, desc=desc, social_image_alt=cover_alt, social_desc=service['description'],
                 url=url, img=cover, w=1200, h=900, lds=[service, crumb_ld(trail), faq_ld(faq)],
                 wa=r['wa'], main=main, order_context=True,
                 nav_links=[('#menu','Menu'),('#lunch','Sunday lunch'),('#pairings','Meal ideas'),('#pickup','How to order'),('#faq','FAQ')],
                 social_title='Order Hotel Sri Surya from Avinashi Road, Tirupur | Groods',
                 styles='\n<link rel="stylesheet" href="/assets/four-monkeys.css?v=1">\n<link rel="stylesheet" href="/assets/sri-surya.css?v=3">')

# Full pages for every other restaurant: words live in tools/restaurants.json.
# Only add facts that are confirmed. Never mention what things cost. Leave out postcode if unknown.
with open(os.path.join(ROOT, 'tools', 'restaurants.json'), encoding='utf-8') as f:
    DETAILS = json.load(f)

def detail_page(r, url, trail, service, cards):
    n = r['name']; inf = INFO[n]; d = DETAILS[n]
    title = f'{n}, {inf["area"]}: Delivery in Tirupur | Groods'
    if len(title) > 62: title = f'{n} Home Delivery in Tirupur | Groods'
    if len(title) > 62: title = f'{n} Delivery in Tirupur | Groods'
    title = inf.get('seo_title', title)
    desc = inf.get('seo_desc', f'{n} ({inf["area"]}) home delivery in Tirupur: {", ".join(inf["dishes"][:3])}. Order on WhatsApp or call 90921 62170.')
    service['description'] = desc
    _, courses, pairs, order = restaurant_highlights(r, url, service, None, d['street'], d.get('postcode'), d['cuisines'], d)
    faq = [(f'How do I order from {n} online?', f'Tap Order on WhatsApp or call Groods on 90 921 621 70. Tell us your dishes and delivery address. We’ll check with {n} and confirm your order before pickup.')]
    faq += [tuple(x) for x in d['faq']]
    faq += [(f'What time can I order from {n}?', 'Groods delivers daily from 11 am to 3:30 pm and 6 pm to 10 pm. Pickup depends on the restaurant’s hours and what’s available.'),
            ('How can I pay for my order?', 'You can pay online or on delivery.')]
    kicker, feature_title, feature = d['feature']
    pickup_title, pickup = d['pickup']
    intro = '\n'.join(f'      <p>{p}</p>' for p in d['intro'])
    ta_title, *ta = d['ta']
    ta = '\n'.join(f'      <p>{p}</p>' for p in ta)
    w, h = (1028, 924) if n == VENU else (480, 360)
    guide = '\n  <a href="/biryani-delivery-tirupur/">Tirupur biryani guide</a>' if any('Biryani' in x for x in inf['dishes']) else ''
    main = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(trail)}
      <span class="eyebrow">{html.escape(inf['area'])} · Tirupur</span>
      <h1>{n} <em>home delivery in Tirupur</em></h1>
      <p class="lead">{d['lead']}</p>
      <div class="cta-row" id="heroCta">
        {order}
        <a class="jump" href="#menu">Explore the menu <svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
      </div>
      <p class="note">We’ll check what’s available and confirm your order on WhatsApp.</p>
    </div>
    <div class="hero-art rest-art">
      <img src="{r['img']}" width="{w}" height="{h}" fetchpriority="high" alt="{n}, {inf['area']}, Tirupur">
    </div>
  </div>
</section>

<section class="sec" id="menu" aria-labelledby="menu-title">
  <div class="wrap split">
    <div class="intro">
      <span class="eyebrow">Groods’ top picks</span>
      <h2 id="menu-title">{d['intro_title']}</h2>
{intro}
      <a class="jump" href="#pairings">See our meal pairings <svg aria-hidden="true"><use href="#i-arrow"/></svg></a>
    </div>
    <div class="courses">
      <h3 class="menu-heading">{n} menu highlights</h3>
{courses}
      <p class="note">These are popular dishes, not the full menu. Ask us about anything else.</p>
    </div>
  </div>
</section>

<section class="wrap dessert text" id="pick">
  <div>
    <span class="kicker">{kicker}</span>
    <h2>{feature_title}</h2>
    <p>{feature}</p>
    {order}
  </div>
</section>

<section class="sec" id="pairings">
  <div class="wrap">
    <div class="sec-head">
      <span class="eyebrow">Meal ideas</span>
      <h2>What to order together from {n}</h2>
    </div>
    <dl class="pairs">
{pairs}
    </dl>
  </div>
</section>

<section class="sec" id="pickup">
  <div class="wrap">
    <div class="pickup-grid text">
      <div>
        <span class="eyebrow">Pickup and delivery</span>
        <h2>{pickup_title}</h2>
        <p>{pickup}</p>
        <p><strong>Groods delivery hours</strong><br>11 am to 3:30 pm and 6 pm to 10 pm daily</p>
        <div class="cta-row">{order}<a class="jump" href="tel:+919092162170"><svg aria-hidden="true"><use href="#i-phone"/></svg>Call Groods</a></div>
      </div>
    </div>
    <div class="tamil" lang="ta">
      <h2>{ta_title}</h2>
{ta}
    </div>
  </div>
</section>

{faq_section(f'{n} delivery in Tirupur', faq)}

<section class="sec partners" id="more" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head rv" style="margin-bottom:24px"><h2>More restaurants in Tirupur</h2></div>
    <ul class="p-grid rv">
{cards}
    </ul>
  </div>
</section>

<nav class="wrap related" aria-label="Explore more in Tirupur">
  <a href="/restaurants/">All restaurants</a>{guide}
  <a href="/food-delivery-tirupur/">Food delivery in Tirupur</a>
</nav>'''
    return shell(title=title, desc=desc, url=url, img=r['img'].replace('/assets/', '', 1), w=w, h=h,
                 lds=[service, crumb_ld(trail), faq_ld(faq)], wa=r['wa'], main=main, order_context=True,
                 nav_links=[('#menu','Menu'),('#pairings','Meal ideas'),('#pickup','How to order'),('#faq','FAQ')],
                 styles='\n<link rel="stylesheet" href="/assets/four-monkeys.css?v=1">\n<link rel="stylesheet" href="/assets/restaurant.css?v=1">')

def rest_page(r):
    n = r['name']; path = f"/restaurants/{r['slug']}/"; url = SITE + path
    alt = f' (also searched as {ALSO[n]})' if n in ALSO else ''
    wa = r['wa']
    trail = [('Home', '/'), ('Restaurants', '/restaurants/'), (n, path)]
    faq = [
      (f'Does {n} deliver in Tirupur?', f'Yes. You can get {n} delivered to your home or office anywhere in Tirupur through Groods. Message us on WhatsApp or call 90 921 621 70 with your order.'),
      (f'How do I order {n} food online?', f'Tap “Order from {n}” on this page to send us a WhatsApp message, then tell us the dishes you want and your address. We confirm your order, pick up your food from {n} and deliver it.'),
      (f'What time can I order from {n}?', 'Groods delivers every day from 11:00 am to 3:30 pm and from 6:00 pm to 10:00 pm, as long as the restaurant is open.'),
      ('How can I pay for my order?', 'You can pay online or on delivery.'),
    ]
    inf = INFO.get(n)
    if n == 'Sandwich 99':
        faq = SANDWICH_FAQ
    elif inf:
        faq.insert(0, (f'What is {n} known for?', f"{n} serves {inf['style']}. Popular orders include {', '.join(inf['dishes'][:-1])} and {inf['dishes'][-1]}. Based in {inf['where']}, Tirupur."))
    if inf and inf.get('extra_faq'):
        faq[1:1] = inf['extra_faq']
    same = [x for x in REST if x['group'] == r['group'] and x is not r]
    if n in (ALAGAPPA, VENU):
        same.sort(key=lambda x: x['name'] not in (ALAGAPPA, VENU))
    others = (same + [x for x in REST if x['group'] != r['group']])[:5]
    cards = '\n'.join(pcard(x) for x in others)
    lds = [
      {"@context":"https://schema.org","@type":"Service","name":f"{n} home delivery in Tirupur","serviceType":"Food delivery",**({"alternateName":SPELL[n]} if n in SPELL else {}),
       "description":f"Home delivery of food from {n} in Tirupur by Groods.","url":url,"areaServed":CITY,
       "potentialAction":{"@type":"OrderAction","target":{"@type":"EntryPoint","urlTemplate":wa,"actionPlatform":["http://schema.org/DesktopWebPlatform","http://schema.org/MobileWebPlatform"]},"deliveryMethod":"http://purl.org/goodrelations/v1#DeliveryModeOwnFleet"},
       "provider":{"@type":"LocalBusiness","@id":f"{SITE}/#business","name":"Groods","telephone":"+919092162170","url":f"{SITE}/"}},
      crumb_ld(trail), faq_ld(faq)]
    if n == 'Four Monkeys':
        return four_monkeys_page(r, url, trail, lds[0])
    if n == 'Hotel Sri Surya':
        return sri_surya_page(r, url, trail, lds[0])
    if n == 'Sandwich 99':
        return sandwich_page(r, url, trail, lds)
    if n in DETAILS:
        return detail_page(r, url, trail, lds[0], cards)
    lead = f'Craving {n}{alt}? Order on WhatsApp and Groods will pick up your food from {n} and deliver it to your door anywhere in Tirupur.'
    cta = f'Order from {n}'
    img_alt = f'{n}, Tirupur'
    w, h = 480, 360
    main = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(trail)}
      <span class="eyebrow"><span class="pulse"></span>{html.escape(r['group'])} · {html.escape(inf['area'] + ', ') if inf else ''}Tirupur</span>
      <h1>{n} <em>home delivery in Tirupur</em></h1>
      <p class="lead">{lead}</p>
      <div class="cta-row" id="heroCta">
        <a class="btn btn-wa btn-lg" href="{wa}" target="_blank" rel="noopener" data-label="{n}"><svg><use href="#i-wa"/></svg>{cta}</a>
        <a class="btn btn-call btn-lg" href="tel:+919092162170"><svg><use href="#i-phone"/></svg>Call 90 921 621 70</a>
      </div>
      <a class="hero-rate" href="{REVIEWS}" target="_blank" rel="noopener"><span class="stars" aria-hidden="true">★★★★★</span><span>Groods: <b>4.7</b> on Google · 91 reviews</span></a>
    </div>
    <div class="hero-art rest-art">
      <img src="{r['img']}" width="{w}" height="{h}" alt="{img_alt}">
    </div>
  </div>
</section>

'''
    main += f'''<section class="sec" id="about">
  <div class="wrap svc-body">
    <div class="rv">
      <span class="eyebrow">Partner restaurant</span>
      <h2>Order {n} without leaving home</h2>
      <p>{n} is one of Groods’ partner restaurants in Tirupur{(' and serves ' + inf['style']) if inf else ''}. {('Based in ' + inf['where'] + ', Tirupur.') if inf else ''} You don’t need an app or an account: just send us your order on WhatsApp or call us, and our rider brings it to your home or office.</p>
      {('<h3>Popular orders from ' + n + '</h3><ul style="margin:8px 0 16px;padding-left:20px;list-style:disc">' + ''.join('<li>' + html.escape(d) + '</li>' for d in inf['dishes']) + '</ul>') if inf else ''}
      {('<p>' + inf['also_line'] + '</p>') if inf and inf.get('also_line') else ''}
      {('<p lang="ta">' + inf['ta'] + ' ' + CALL_TA + '</p>') if inf and inf.get('ta') else ''}
      {('<p>More like this: ' + '<a class="inline" href="' + inf['see_also'][0] + '">' + inf['see_also'][1] + '</a>.</p>') if inf and inf.get('see_also') else ''}
      <p>Want something from another restaurant too? Add it to the same message. See all <a class="inline" href="/restaurants/">restaurants that deliver in Tirupur</a> or read about our <a class="inline" href="/food-delivery-tirupur/">food delivery in Tirupur</a>.</p>
    </div>
    <div class="svc-box rv">
      <h3>Why order through Groods</h3>
      <ul class="points">
        <li><span class="tick"><svg><use href="#i-check"/></svg></span><div><b>Order on WhatsApp</b><span>No app, no sign-up. Just message us.</span></div></li>
        <li><span class="tick"><svg><use href="#i-check"/></svg></span><div><b>Order confirmed first</b><span>We check the details with you before we pick up.</span></div></li>
        <li><span class="tick"><svg><use href="#i-check"/></svg></span><div><b>Local Tirupur riders</b><span>Delivered with care, rated 4.7 on Google.</span></div></li>
        <li><span class="tick"><svg><use href="#i-check"/></svg></span><div><b>Pay online or on delivery</b><span>Whichever is easier for you.</span></div></li>
      </ul>
    </div>
  </div>
</section>'''
    main += f'''

{STEPS}

{faq_section(f'{n} delivery: FAQs', faq)}

<section class="sec partners" id="more" style="padding-top:0">
  <div class="wrap">
    <div class="sec-head rv" style="margin-bottom:24px"><h2>More restaurants in Tirupur</h2></div>
    <ul class="p-grid rv">
{cards}
    </ul>
    <p class="all-rest"><a href="/restaurants/">See all restaurants <svg><use href="#i-arrow"/></svg></a></p>
  </div>
</section>'''
    title = f'{n} Delivery in Tirupur | Groods' if len(n) > 22 else f'{n} Home Delivery in Tirupur | Groods'
    if inf and len(f'{n}, {inf["area"]}: Delivery in Tirupur | Groods') <= 62:
        title = f'{n}, {inf["area"]}: Delivery in Tirupur | Groods'
    desc = f'{n}' + (f' ({ALSO[n]})' if n in ALSO else '') + ' home delivery in Tirupur' + (f' for {inf["style"]}' if inf else '') + '. Order on WhatsApp or call 90921 62170: Groods picks up from the restaurant and delivers to your door, 11 am-3:30 pm and 6-10 pm.'
    if len(desc) > 165:
        top = ', '.join(inf['dishes'][:3]) + '. ' if inf else ''
        desc = f'{n} ({inf["area"]}) home delivery in Tirupur: {top}Order on WhatsApp or call 90921 62170.' if inf else f'{n} home delivery in Tirupur. Order on WhatsApp or call 90921 62170: Groods picks up from the restaurant and delivers to your door, 11 am-3:30 pm and 6-10 pm.'
    if inf and inf.get('seo_title'): title = inf['seo_title']
    if inf and inf.get('seo_desc'): desc = inf['seo_desc']
    return shell(title=title, desc=desc, url=url, img=r['img'].replace('/assets/', '', 1), w=w, h=h, lds=lds, wa=wa, main=main)

def rest_index():
    path = '/restaurants/'; url = SITE + path
    wa = WA + quote('Hi Groods, I would like to order food.')
    trail = [('Home', '/'), ('Restaurants', path)]
    groups = {}
    for r in REST: groups.setdefault(r['group'], []).append(r)
    blocks = '\n'.join(
        f'''    <div class="p-group rv">
      <h2 class="p-title">{html.escape(gname)}</h2>
      <ul class="p-grid">
''' + '\n'.join(pcard(x, '        ') for x in rs) + '''
      </ul>
    </div>''' for gname, rs in groups.items())
    names = ', '.join(r['name'] for r in REST[:4])
    short = ', '.join(r['name'] for r in REST[:3])
    lds = [
      {"@context":"https://schema.org","@type":"CollectionPage","name":"Restaurants that deliver in Tirupur","url":url,"about":{"@type":"Thing","name":"Food delivery in Tirupur"},
       "mainEntity":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"name":r['name'],"url":f"{SITE}/restaurants/{r['slug']}/"} for i,r in enumerate(REST)]}},
      crumb_ld(trail)]
    main = f'''<section class="hero post-hero">
  <div class="wrap post">
    {crumbs(trail)}
    <span class="eyebrow"><span class="pulse"></span>{len(REST)} partner restaurants</span>
    <h1>Restaurants that deliver in <em>Tirupur</em></h1>
    <p class="lead">Order from {names} and more. Tap a restaurant to see how to order, or tap “Order now” to send us your order on WhatsApp.</p>
    <div class="cta-row" id="heroCta">
      <a class="btn btn-wa btn-lg" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg>Order on WhatsApp</a>
      <a class="btn btn-call btn-lg" href="tel:+919092162170"><svg><use href="#i-phone"/></svg>Call 90 921 621 70</a>
    </div>
  </div>
</section>

<section class="sec partners" id="about" style="padding-top:24px">
  <div class="wrap">
{blocks}
    <p class="all-rest rv">Don’t see your favourite? We pick up from any restaurant in Tirupur. <a href="/food-delivery-tirupur/">More about food delivery in Tirupur <svg><use href="#i-arrow"/></svg></a></p>
    {PROMO}
  </div>
</section>'''
    return shell(title='Restaurants That Deliver in Tirupur | Groods',
                 desc=f'Restaurants with home delivery in Tirupur (Tiruppur): {short} and more. Order on WhatsApp or call 90921 62170.',
                 url=url, img='rider-food.webp', w=373, h=543, lds=lds, wa=wa, main=main)


def order_page():
    path = '/order/'; url = SITE + path
    wa = WA + quote('Hi Groods, I would like to place an order.')
    trail = [('Home', '/'), ('Order', path)]
    groups = {}
    for r in REST: groups.setdefault(r['group'], []).append(r)
    blocks = '\n'.join(
        f'''    <div class="p-group rv">
      <h2 class="p-title">{html.escape(gname)}</h2>
      <ul class="p-grid">
''' + '\n'.join(pcard(x, '        ') for x in rs) + '''
      </ul>
    </div>''' for gname, rs in groups.items())
    svc = ''.join(
        f'<a class="btn btn-wa btn-lg" href="{WA + quote(s["wa"])}" target="_blank" rel="noopener" data-label="{s["short"]}"><svg><use href="#i-wa"/></svg>{lbl}</a>'
        for s, lbl in [(SERVICES['food'], 'Order food'), (SERVICES['parcels'], 'Send a parcel'), (SERVICES['medicines'], 'Order medicines'), (SERVICES['groceries'], 'Order groceries')])
    lds = [
      {"@context":"https://schema.org","@type":"WebPage","name":"Order delivery in Tirupur","url":url,
       "about":{"@type":"Thing","name":"Food, parcel, medicine and grocery delivery in Tirupur"},
       "potentialAction":{"@type":"OrderAction","target":{"@type":"EntryPoint","urlTemplate":url,"actionPlatform":["http://schema.org/DesktopWebPlatform","http://schema.org/MobileWebPlatform"]},"deliveryMethod":"http://purl.org/goodrelations/v1#DeliveryModeOwnFleet"}},
      crumb_ld(trail)]
    main = f'''<section class="hero post-hero">
  <div class="wrap post">
    {crumbs(trail)}
    <span class="eyebrow"><span class="pulse"></span>Order in Tirupur</span>
    <h1>Order food, parcels, medicines and groceries <em>on WhatsApp</em></h1>
    <p class="lead">No app and no sign-up. Pick what you need, send us a message, and our rider brings it to your door anywhere in Tirupur. You can pay online or on delivery.</p>
    <div class="order-grid" id="heroCta">
      {svc}
      <a class="btn btn-call btn-lg" href="tel:+919092162170"><svg><use href="#i-phone"/></svg>Or call 90 921 621 70</a>
    </div>
  </div>
</section>

<section class="sec partners" id="about" style="padding-top:24px">
  <div class="wrap">
    <div class="sec-head rv"><h2>Order from a partner restaurant</h2><p>Tap “Order now” on a restaurant to send us your order on WhatsApp.</p></div>
{blocks}
    <p class="all-rest rv">Don’t see your favourite? We pick up from any restaurant in Tirupur. <a href="/food-delivery-tirupur/">More about food delivery in Tirupur <svg><use href="#i-arrow"/></svg></a></p>
  </div>
</section>

{STEPS}'''
    return shell(title='Order Delivery in Tirupur on WhatsApp | Groods',
                 desc='Order food, parcels, medicines and groceries in Tirupur. Pick a restaurant or service and send your order on WhatsApp, or call 90921 62170.',
                 url=url, img='rider-food.webp', w=373, h=543, lds=lds, wa=wa, main=main)

for r in REST:
    d = os.path.join(ROOT, 'restaurants', r['slug']); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'index.html'), 'w', encoding='utf-8', newline='\n').write(rest_page(r))
open(os.path.join(ROOT, 'restaurants', 'index.html'), 'w', encoding='utf-8', newline='\n').write(rest_index())
os.makedirs(os.path.join(ROOT, 'order'), exist_ok=True)
open(os.path.join(ROOT, 'order', 'index.html'), 'w', encoding='utf-8', newline='\n').write(order_page())
print('restaurants', len(REST), [r['slug'] for r in REST])


# ---------- optional: rebuild sitemap.xml from every index.html ----------
if '--sitemap' in sys.argv:
    import datetime, glob
    today = datetime.date.today().isoformat()
    pages = sorted(set(os.path.relpath(p, ROOT).replace(os.sep, '/')
                       for p in glob.glob(os.path.join(ROOT, '**', 'index.html'), recursive=True)
                       if not {'tools', 'order-demo', 'groods-promo'}.intersection(os.path.relpath(p, ROOT).split(os.sep))))
    locs = [SITE + '/' + ('' if p == 'index.html' else p[:-len('index.html')]) for p in pages]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    import subprocess
    def lastmod(p):
        # today if the file has uncommitted changes, else the date of its last commit
        try:
            if subprocess.run(['git', 'status', '--porcelain', '--', p], cwd=ROOT, capture_output=True, text=True).stdout.strip(): return today
            d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', p], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            return d or today
        except Exception: return today
    xml += ''.join(f'  <url><loc>{u}</loc><lastmod>{lastmod(p)}</lastmod></url>\n' for u, p in zip(locs, pages)) + '</urlset>\n'
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8', newline='\n').write(xml)
    print('sitemap', len(locs), 'urls')

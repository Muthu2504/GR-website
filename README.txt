Groods static website
=====================
Files:  index.html (the whole page)  |  favicon.svg  |  assets/ (images)

To go live: upload this whole folder to any static host (Netlify, Vercel,
Cloudflare Pages, GitHub Pages, or your domain's cPanel public_html).
index.html must stay at the top of the folder next to the assets folder.

Contact number used everywhere: 90 921 621 70
  Call link:      tel:+919092162170
  WhatsApp link:  https://wa.me/919092162170
Search index.html for "919092162170" to change it.

Sub-pages and the homepage <style id="home-css"> block are generated.
Edit assets/site.css and assets/buttons.css for styles. Change index.html
or the text in tools/build_pages.py for content, then run:

  python tools/build_pages.py --sitemap

For CSS-only updates, run python tools/build_pages.py without --sitemap.
Deploy the generated HTML and assets together. assets/mobile/ contains the
small AVIF illustrations. Keep the original WebP files for desktop and fallback.
assets/fonts/ contains the Latin subsets of Bricolage Grotesque (600-700)
and Funnel Sans (400-600) from Fontsource and their OFL licenses.
tools/nginx-performance.conf is a reference for server configuration.

To add a restaurant: add its 480x360 .webp to assets/partners/, copy a
restaurant card in the partners section of index.html, edit it, then run
the command above. Full steps are at the top of tools/build_pages.py.

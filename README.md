# Horizon — Terra & Luna

Koncept-sajt (portfolio) za dve izmišljene kuće. Statični HTML/CSS/JS, bez okvira i bez zavisnosti.

- `tools/content.py` — sav tekst (EN i SR) i podaci o kućama
- `tools/build.py` — pravi `dist/` (stranice EN + /sr/, sitemap, robots, _redirects)
- `tools/make_images.py` — AVIF/WebP slike u više širina (pokreće se samo kad se slike promene)
- `tools/site_plans.py` — planovi kao SVG bez teksta + nazivi soba (HTML tekst, zbog prevoda)
- `src/assets/` — CSS, JS, fontovi, slike, planovi

Lokalno: `python3 tools/build.py && cd dist && python3 -m http.server`

Netlify: build komanda `python3 tools/build.py`, objavljuje se `dist/`. Forma radi preko Netlify Forms (ime forme `viewing`).
Pre objave promeniti `SITE` u `tools/content.py` na pravu adresu (canonical, hreflang, sitemap, slika za deljenje).

Video (obilazak, spuštanje kamere, okretanje kuće) još nije ubačen: obilazak trenutno radi sa slikama.

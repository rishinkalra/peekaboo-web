# peekaboo.rishinkalra.com

Website for **Peekaboo: Baby Play** (iPhone and iPad, App Store id 6830554226): the home page, guides for parents,
help, and the privacy policy. Served by GitHub Pages from `docs/`.

- Edit pages in `content/`. Each file starts with a `<!--meta {...} -->` JSON block (title, description, h1, …).
  `content/guides/<slug>.html` becomes `/guides/<slug>/`.
- Run `python3 tools/build.py` to regenerate `docs/` (head tags, structured data, top bar, footer, sitemap, robots).
  Commit `docs/` with the content change.
- App Store buttons use campaign links (`ct=website`, `web-nav`, `web-guide`, `web-help`, `web-footer`), which show up
  in App Store Connect › Analytics › Sources once a campaign has 5 first-time downloads.
- No analytics, cookies or tracking on the site. Measure search with Google Search Console.

When the app's grown-ups exit changes (the labelled "Grown-ups" button in 1.0.2), update `content/help.html` and
`content/guides/lock-iphone-to-one-app-for-toddlers.html`, which describe the small lock in the corner.

Parent reviews go in `content/reviews.json` as `[{"quote": "...", "name": "Priya", "detail": "mum of a 14-month-old", "stars": 5}]`.
The "What parents say" section on the home page appears only when the list has entries. Use only real quotes from
parents who agreed to be quoted, word for word.

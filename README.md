# Versalo landing page

One-page landing page for Versalo (a fictional product that translates Shopify stores into 30 languages).

Live: https://kapilshipturtle.github.io/versalo-landing/

## What is in it
- Plain HTML, inline CSS and ~40 lines of vanilla JS. No framework, no web fonts, no external requests, so the page loads fast on mobile.
- Signup form with field-level errors (empty name, invalid email), success message without a reload, and on success exactly:
  `window.dataLayer.push({event: "generate_lead", plan: "starter"})`
- Title, meta description, Open Graph title/description/image (1200x630, absolute URL), canonical link.
- Responsive down to 360 px with no sideways scrolling.

## Tests
`tests/check_page.py` (Playwright) opens the page and checks every requirement in the brief:
no horizontal scroll at 360/390/1280 px, exact headline, 3 benefit blocks, pricing card, all meta tags,
errors for empty name and 5 invalid emails, no dataLayer push on invalid input, success without reload,
and exactly one `generate_lead` push.

```
python3 -m http.server 8000 &
python3 tests/check_page.py http://localhost:8000/
```

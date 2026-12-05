# Versalo landing page

One-page landing page for Versalo (a fictional product that translates Shopify stores into 30 languages).

Live: https://kapilshipturtle.github.io/versalo-landing/

## What is in it
- Plain HTML, inline CSS and ~70 lines of vanilla JS. No framework, no web fonts, no external requests, so the page loads fast on mobile.
- Signup form with field-level errors (empty name, invalid email), success message without a reload, and on success exactly:
  `window.dataLayer.push({event: "generate_lead", plan: "starter"})`
- Title, meta description, Open Graph title/description/image (1200x630, absolute URL), canonical link.
- Responsive down to 360 px with no sideways scrolling.

## Tests
`tests/check_page.py` (Playwright, 41 checks) covers the brief's browser-checkable requirements:
no horizontal scroll at 360/390/1280 px, exact headline, 3 benefit blocks, pricing card, all meta tags,
errors for an empty name and 9 invalid emails, 5 valid email formats accepted, errors clearing as you type,
no dataLayer push on invalid input, success without reload, exactly one `generate_lead` push (also on a
double submit), and no email in the URL when JavaScript is off.

Not covered by the script: PageSpeed (checked separately at pagespeed.web.dev, mobile 100) and a manual
screen-reader pass.

```
python3 -m http.server 8000 &
python3 tests/check_page.py http://localhost:8000/
```

# Developer portfolio page

A single, self-contained HTML page (`index.html`). All CSS and the small script are inline. It uses no frameworks, no CDNs and no build step, and it makes no network requests.

## Open it

- Double-click `site/index.html`, or open it from your browser with File > Open.
- Or serve the folder locally, for example `python -m http.server -d site 8000`, then go to http://localhost:8000.

The page follows your OS light/dark setting (`prefers-color-scheme`).

## Replace the placeholders

Every spot to edit has a `<!-- PLACEHOLDER: ... -->` comment right above it. Search `index.html` for `PLACEHOLDER` to find them all:

| Where | What to change |
|-------|----------------|
| `<title>` and `<meta name="description">` | "Your Name" |
| Header brand, hero `<h1>`, footer | "Your Name" |
| Hero | One-line pitch; optionally replace the inline SVG avatar with `<img src="photo.jpg" alt="Photo of ...">` |
| About | Bio paragraphs |
| Skills | Items in the Languages, Frameworks and Tools lists |
| Projects | Title, description, tech tags, and the repo and demo URLs for each of the 3 cards (also the hidden "for Project ..." link text) |
| Experience | Role, company, dates and description for each timeline entry |
| Contact | `you@example.com` (both the `mailto:` link and its text), GitHub and LinkedIn URLs |

Colours live in CSS variables at the top of the `<style>` block: `:root` for light mode, and the `prefers-color-scheme: dark` block for dark mode. If you change them, keep text contrast at WCAG AA (4.5:1) or better.

## Check it

```bash
npx --yes html-validate site/index.html
```

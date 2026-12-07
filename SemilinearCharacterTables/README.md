# Website

A small static site in plain HTML, with LaTeX and collapsible sections. There is no build step and nothing to install.

## Files

| File | What it is |
| --- | --- |
| `index.html`, `character-tables.html`, `how-to-edit.html` | The pages. This is what you edit day to day. |
| `config.js` | Site title, menu, footer, LaTeX macros. |
| `assets/style.css` | Appearance. Colours and fonts are variables at the top. |
| `assets/site.js` | Fills in the header, menu and footer, and renders the LaTeX. Rarely needs touching. |
| `.nojekyll` | Tells GitHub Pages to serve the files as they are. Keep it. |

The syntax cheat sheet is `how-to-edit.html`.

## Preview on your computer

Double-click `index.html`. (You need an internet connection, because the LaTeX renderer is loaded from the web.)

## Put it on GitHub Pages

1. Create a new public repository on GitHub.
2. Upload everything in this folder to it, including `.nojekyll` (it is a hidden file; "Add file → Upload files" accepts it, or use `git`).
3. In the repository: Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. After a minute the site is at `https://YOUR-USERNAME.github.io/YOUR-REPO/`.

## Editing

- On GitHub: open a page, click the pencil, edit, commit. The site updates in about a minute.
- On your computer: edit the files in any text editor, then commit and push.

## Notes

- LaTeX is rendered by KaTeX, loaded from the jsDelivr CDN (version pinned at the top of each page). KaTeX covers most of LaTeX math, including `array`; the list of supported commands is at https://katex.org/docs/supported.html.

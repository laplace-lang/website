# laplace-lang.org

Source of the Laplace website and documentation, built with
[Astro Starlight](https://starlight.astro.build).

```sh
npm install
npm run dev       # local server at http://localhost:4321
npm run build     # static site in dist/
```

## Layout

- `src/content/docs/` — one `.md`/`.mdx` file per page; the sidebar order is in `astro.config.mjs`.
- `src/grammars/` — TextMate grammars for `.laplace`, `.laplacelib`, `.laplacetest`,
  `.lapkernel` and `.lapsampler`, copied from
  [laplace_tools](https://github.com/laplace-lang/laplace_tools) (`vscode-laplace/syntaxes`).
  Refresh with `npm run sync-grammars` (expects `laplace_tools` checked out next to this repo).
  Code fences use the language names `laplace`, `laplacelib`, `laplacetest`, `lapkernel`,
  `lapsampler`, and `stan` (highlighted with the laplace grammar).
- `src/assets/` — the logo (vector redraw of the org avatar) and the calligraphic L
  file icon from the editor extension.
- `src/styles/theme.css` — colours and fonts.
- `src/components/Draft.astro` — placeholder for pages not written yet.

Maths: `$...$` and `$$...$$` render with KaTeX.

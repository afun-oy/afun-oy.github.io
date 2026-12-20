# aFun Oy website

One page, built with [Astro](https://astro.build) and published by GitHub Pages:
`.github/workflows/deploy.yml` runs on every push to `main`.

- Edit `src/pages/index.astro`. The business ID and the email are at the top.
- Preview on your computer: `npm install`, then `npm run dev`, and open http://localhost:4321.
- Build: `npm run build` (the output goes to `dist/`).

How changes get here: a branch and a pull request whose title follows Conventional Commits
(`docs: …`, `fix: …`, `feat: …`); the build and the title check must pass; then squash-merge.
`main` is protected, and a local hook blocks direct pushes (`git config core.hooksPath .githooks`).

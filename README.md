# aFun Oy website

Three short pages, built with [Astro](https://astro.build) and published by GitHub Pages:
`.github/workflows/deploy.yml` runs on every push to `main`.

- The pages are in `src/pages`, what they share is in `src/layouts/Page.astro`, the business ID and the email are in `src/company.ts`.
- Every pull request is built by GitHub; that is enough for a change of the text.
- Preview on your computer, if you must: `npm ci`, then `npm run dev`, and open http://localhost:4321. This runs other people's code on your computer.

How changes get here: a branch and a pull request whose title follows Conventional Commits
(`docs: …`, `fix: …`, `feat: …`); the build and the title check must pass; then squash-merge.
`main` is protected, and a local hook blocks direct pushes (`git config core.hooksPath .githooks`).

## Versions

Semantic Versioning: `python3 -I tools/release.py` opens a release pull request with the next version and the changelog, made from the titles since the
last one. Merging it publishes the page, tags `vX.Y.Z` and makes a [release](https://github.com/afun-oy/afun-oy.github.io/releases) with the finished
page as a zip, so that any version can be looked at again.

## Safety

The pages themselves are plain HTML: no scripts, no cookies, nothing from other sites (a content security policy says so to the browser).
What could be attacked is the way it is built, so:

- **Packages** (`.npmrc`): nothing runs when a package is installed, nothing younger than a week is taken, and only the npm registry counts.
  The lock file fixes every version and its checksum; `npm audit signatures` checks npm's signature on each.
- **Node.js** is always the latest LTS, with the npm that comes with it. An older npm is refused (`devEngines` in `package.json`), because it
  wouldn't know the settings above.
- **Building** (`deploy.yml`): in an empty machine at GitHub that may only read this repository, has no secrets, and no network while it builds.
  Only the publishing step may publish, only from `main`.
- **GitHub Actions**: only GitHub's own, each pinned to one exact version. The repository's settings refuse all others.
- **Pull requests**: no package with a known weakness gets in (`dependencies.yml`); code scanning, secret scanning and alerts are on; a workflow of
  someone from outside runs only after an approval.
- **Updates** are made on purpose, in a pull request: change the version in `package.json`, then `npm install --package-lock-only`. For an action, look up
  the commit of the new release and change the pin and its comment.

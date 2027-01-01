# Website

A static site made with [Astro](https://astro.build/). It reads `../data/resources.yml`, the same file that the main README is generated from, so there is nothing to keep in sync.

You need Node.js 22.23.4 or newer.

```bash
npm ci
npm run dev
```

Before you open a pull request:

```bash
npm run check
npm test
npm run build
npm run test:site
```

## Where things are

* `src/pages`: home, paths, library and the 404 page
* `src/lib/search.ts`: the search and filter rules
* `src/lib/map.ts`: the position of every station on the home page map. Edit it when a path gets a new `stop`
* `src/styles/global.css`: colours and layout

Progress and saved entries stay in the visitor's browser. The site has no accounts, cookies or analytics, and it loads nothing from other sites.

The code is under the [MIT License](../scripts/LICENSE). The font is Overpass, under the SIL Open Font License.

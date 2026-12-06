# SEO Site Audit — Reference Library

Snippets describe one fictional site, Larkspur Coffee Roasters at `https://larkspur.example`; replace its values with the audited site's. Sections follow the audit steps in [workflow.md](workflow.md).

## Step B: Crawl and index controls

### robots.txt

```
# https://larkspur.example/robots.txt (production)
User-agent: *
Disallow: /cart/
Disallow: /checkout/
Disallow: /account/
Disallow: /*?sort=

Sitemap: https://larkspur.example/sitemap.xml
```

robots.txt controls crawling, not indexing: a disallowed URL that other pages link to can still be indexed without its content. To keep a page out of the index, let it be crawled and serve `noindex`.

### Robots meta tag

| `content` value      | Effect                                    | Typical page                                   |
| -------------------- | ----------------------------------------- | ---------------------------------------------- |
| `index, follow`      | The default; same as omitting the tag     | Every normal page                              |
| `noindex, follow`    | Leaves the index; its links still count   | Internal search results, thin filter pages     |
| `noindex, nofollow`  | Leaves the index; its links are ignored   | Staging, previews, drafts                      |
| `index, nofollow`    | Stays indexed; its links are ignored      | Pages of untrusted user-submitted links        |

```html
<meta name="robots" content="noindex, follow">
```

### sitemap.xml

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://larkspur.example/</loc>
    <lastmod>2026-11-02</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
  <url>
    <loc>https://larkspur.example/beans/ethiopia-guji</loc>
    <lastmod>2026-10-18</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.6</priority>
  </url>
</urlset>
```

Set `<priority>` by the tiers in workflow.md Step B. Google ignores `<priority>` and `<changefreq>` and reads `<lastmod>` only when it tracks real content changes, so a `lastmod` stamped with the build time is a finding.

### Canonical

```html
<link rel="canonical" href="https://larkspur.example/beans/ethiopia-guji">
```

Each indexable page names itself with one absolute URL, on the preferred protocol and host, without tracking or sort parameters.

### hreflang (multilingual sites)

```html
<!-- In the <head> of both the English and the German page -->
<link rel="alternate" hreflang="en-us" href="https://larkspur.example/beans/ethiopia-guji">
<link rel="alternate" hreflang="de-de" href="https://larkspur.example/de/bohnen/ethiopia-guji">
<link rel="alternate" hreflang="x-default" href="https://larkspur.example/beans/ethiopia-guji">
```

- Each page also declares its own language on the root element: `<html lang="de-DE">` on the German page.
- Codes are an ISO 639-1 language, optionally followed by an ISO 3166-1 alpha-2 region (`de`, `de-at`).
- Every language version carries the full set, itself included; a version that is not linked back from the others is ignored.
- `x-default` names the page for visitors who match no listed language, often a language picker.
- Each version's canonical points at itself, never at another language.

## Step C: Meta and share assets

### Head tags for one page

```html
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Ethiopia Guji Light Roast Coffee Beans | Larkspur</title>
  <meta name="description" content="Floral, tea-like single-origin beans, roasted every Tuesday. Order by noon for same-day dispatch, or subscribe and save 10%.">
  <link rel="canonical" href="https://larkspur.example/beans/ethiopia-guji">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Larkspur Coffee Roasters">
  <meta property="og:url" content="https://larkspur.example/beans/ethiopia-guji">
  <meta property="og:title" content="Ethiopia Guji, light roast">
  <meta property="og:description" content="Floral and tea-like, roasted every Tuesday.">
  <meta property="og:image" content="https://larkspur.example/og/ethiopia-guji.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="A bag of Ethiopia Guji beans on a slate counter">

  <meta name="twitter:card" content="summary_large_image">
</head>
```

X reads `og:title`, `og:description` and `og:image` when the matching `twitter:` tags are absent, so `twitter:card` is the only X tag a page needs unless its X copy should differ. Share images work best at 1200×630 (1.91:1) with their size declared.

### Icons and web app manifest

```html
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png"><!-- 180×180 PNG -->
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#2f4a3a">
```

`/manifest.webmanifest`:

```json
{
  "name": "Larkspur Coffee Roasters",
  "short_name": "Larkspur",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#f6f1e7",
  "theme_color": "#2f4a3a",
  "icons": [
    { "src": "/icon-192.png", "type": "image/png", "sizes": "192x192" },
    { "src": "/icon-512.png", "type": "image/png", "sizes": "512x512" },
    { "src": "/icon-maskable.png", "type": "image/png", "sizes": "512x512", "purpose": "maskable" }
  ]
}
```

## Step D: Structured data

JSON-LD for each schema type: [templates/schema-snippets.md](templates/schema-snippets.md). Framework wiring for metadata, JSON-LD, sitemap and robots (Next.js head handling, canonical generation, share images): [templates/nextjs-snippets.md](templates/nextjs-snippets.md).

## Step F: Performance

### Core Web Vitals

Google rates a page "good" when its 75th-percentile field data meets all three:

| Metric                          | Good       | Usual causes when it fails                         | Usual fixes                                                                  |
| ------------------------------- | ---------- | -------------------------------------------------- | ---------------------------------------------------------------------------- |
| LCP, Largest Contentful Paint   | ≤ 2.5 s    | Heavy or late-discovered hero image, slow server   | Compress and resize the hero, raise its fetch priority, cache HTML at a CDN |
| INP, Interaction to Next Paint  | ≤ 200 ms   | Long main-thread tasks, large hydration bundles    | Split long tasks, defer third-party and non-critical scripts                 |
| CLS, Cumulative Layout Shift    | ≤ 0.1      | Media without dimensions, banners injected on top  | Declare `width`/`height` or `aspect-ratio`, reserve space for late content   |

INP replaced FID (good at ≤ 100 ms) in March 2024; older reports still show FID.

### Resource hints

```html
<link rel="preconnect" href="https://cdn.larkspur.example" crossorigin>
<link rel="dns-prefetch" href="https://stats.larkspur.example">
<link rel="preload" href="/fonts/fraunces-var.woff2" as="font" type="font/woff2" crossorigin>
```

Preconnect only to origins the first screen needs, and preload only what the parser discovers late, such as fonts referenced from CSS.

### Images

```html
<!-- The LCP hero: loaded eagerly, at high priority -->
<img src="/img/roastery-1600.avif" width="1600" height="900"
     fetchpriority="high"
     alt="A roaster tipping fresh beans into the cooling tray">

<!-- Below the fold: lazy, with candidates sized to the layout slot -->
<img src="/img/guji-bag-640.webp"
     srcset="/img/guji-bag-320.webp 320w, /img/guji-bag-640.webp 640w, /img/guji-bag-960.webp 960w"
     sizes="(min-width: 960px) 320px, 50vw"
     width="640" height="800" loading="lazy" decoding="async"
     alt="A 250 g bag of Ethiopia Guji">
```

Lazy-loading the hero delays LCP; lazy-load only images that start below the first screen.

## Validation tools

| What to check                                              | Tool                                                                               |
| ---------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Index coverage, sitemaps, crawl stats, one URL's live state | [Google Search Console](https://search.google.com/search-console) and its URL Inspection |
| Eligibility for Google rich results                        | [Rich Results Test](https://search.google.com/test/rich-results)                   |
| JSON-LD syntax for any schema.org type                     | [Schema Markup Validator](https://validator.schema.org/)                           |
| Field and lab Core Web Vitals                              | [PageSpeed Insights](https://pagespeed.web.dev/)                                   |
| Mobile rendering and tap targets                           | Lighthouse in Chrome DevTools, plus a real phone; Google retired its Mobile-Friendly Test in December 2023 |
| Open Graph on Facebook                                     | [Sharing Debugger](https://developers.facebook.com/tools/debug/)                   |
| Open Graph on LinkedIn                                     | [Post Inspector](https://www.linkedin.com/post-inspector/)                         |
| Cards on X                                                 | A draft post: paste the URL and read the preview, since X's Card Validator no longer renders one |

## Recurring findings

| Finding                                                        | Fix                                                                               | Step |
| -------------------------------------------------------------- | --------------------------------------------------------------------------------- | ---- |
| One page reachable at several URLs (parameters, case, slash)   | 301 to the preferred form and a self-referencing canonical                        | B    |
| Opaque URLs such as `/p?id=8812`                               | Lowercase, hyphenated, readable paths such as `/beans/ethiopia-guji`              | B    |
| No sitemap, or one never submitted                             | Generate it at build time, reference it in robots.txt, submit it in Search Console | B    |
| Links to 404s or through redirect chains                       | Crawl on a schedule and point each link at its final URL                          | B, E |
| Copy built around one repeated phrase                          | Write for the reader; the primary phrase belongs in the title and H1, not every line | C  |
| Templates that qualify for JSON-LD but carry none              | Add it in the template, from templates/schema-snippets.md                         | D    |
| Images with no alt text                                        | Describe what the image shows; give decorative images `alt=""`                    | F    |
| Slow pages                                                     | Resize and compress images, serve static assets from a CDN                        | F    |
| Layout that breaks on phones                                   | Test on a real handset as well as in emulation                                    | F    |
| Core Web Vitals checked once at launch                         | Watch the Core Web Vitals report in Search Console after every release            | F    |

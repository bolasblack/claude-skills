# JSON-LD Schema Snippets

Every example describes the same fictional business, Larkspur Coffee Roasters at `https://larkspur.example`, so the blocks can reference each other by `@id`. Replace its values with the audited site's. Embed each block in `<script type="application/ld+json">` on the template it describes, and keep every value identical to what the page visibly shows.

## Organization and WebSite (site-wide, once in the root layout)

```json
{
  "@context": "https://schema.org",
  "@graph": [
    {
      "@type": "Organization",
      "@id": "https://larkspur.example/#org",
      "name": "Larkspur Coffee Roasters",
      "url": "https://larkspur.example/",
      "logo": "https://larkspur.example/brand/larkspur-mark-512.png",
      "sameAs": [
        "https://social.example/@larkspur",
        "https://video.example/c/larkspur-roasters"
      ],
      "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "customer support",
        "email": "hello@larkspur.example",
        "telephone": "+1-503-555-0142"
      }
    },
    {
      "@type": "WebSite",
      "@id": "https://larkspur.example/#site",
      "url": "https://larkspur.example/",
      "name": "Larkspur Coffee Roasters",
      "publisher": { "@id": "https://larkspur.example/#org" },
      "potentialAction": {
        "@type": "SearchAction",
        "target": "https://larkspur.example/search?q={query}",
        "query-input": "required name=query"
      }
    }
  ]
}
```

Google stopped showing the sitelinks search box in November 2024; keep `potentialAction` only for other consumers of the markup.

## BreadcrumbList (every page below the home page)

```json
{
  "@context": "https://schema.org",
  "@type": "BreadcrumbList",
  "itemListElement": [
    { "@type": "ListItem", "position": 1, "name": "Larkspur", "item": "https://larkspur.example/" },
    { "@type": "ListItem", "position": 2, "name": "Beans", "item": "https://larkspur.example/beans/" },
    { "@type": "ListItem", "position": 3, "name": "Ethiopia Guji" }
  ]
}
```

The last crumb is the current page and may omit `item`. The names and order match the visible breadcrumb trail.

## Article (guides, blog posts, news)

```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "mainEntityOfPage": "https://larkspur.example/guides/pour-over-grind-size",
  "headline": "How fine to grind for pour-over",
  "description": "Match grind size to brew time, and adjust one notch at a time.",
  "image": [
    "https://larkspur.example/guides/img/grind-16x9.jpg",
    "https://larkspur.example/guides/img/grind-4x3.jpg",
    "https://larkspur.example/guides/img/grind-1x1.jpg"
  ],
  "datePublished": "2026-03-04T09:30:00-08:00",
  "dateModified": "2026-10-21T16:05:00-07:00",
  "author": {
    "@type": "Person",
    "name": "Mira Okafor",
    "url": "https://larkspur.example/team/mira-okafor"
  },
  "publisher": { "@id": "https://larkspur.example/#org" }
}
```

Dates carry a time zone. `dateModified` changes only with a real content edit. The author URL leads to a page about that person.

## Product with Offer (e-commerce product pages)

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Ethiopia Guji, light roast, 250 g",
  "sku": "LKS-GUJI-250",
  "image": "https://larkspur.example/img/guji-bag-960.webp",
  "description": "Washed heirloom beans from Guji with notes of jasmine, bergamot and peach.",
  "brand": { "@type": "Brand", "name": "Larkspur" },
  "offers": {
    "@type": "Offer",
    "url": "https://larkspur.example/beans/ethiopia-guji",
    "price": "18.50",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock",
    "seller": { "@id": "https://larkspur.example/#org" }
  },
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "4.7",
    "reviewCount": "212"
  }
}
```

## FAQPage

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "When do you ship?",
      "acceptedAnswer": { "@type": "Answer", "text": "Orders placed before noon Pacific ship the same weekday." }
    },
    {
      "@type": "Question",
      "name": "Can you grind the beans for me?",
      "acceptedAnswer": { "@type": "Answer", "text": "Yes. Pick espresso, pour-over or French press grind at checkout." }
    }
  ]
}
```

Since August 2023 Google shows FAQ rich results only for well-known government and health sites; other sites gain little in Google from this markup.

## HowTo

```json
{
  "@context": "https://schema.org",
  "@type": "HowTo",
  "name": "Brew a V60 pour-over",
  "totalTime": "PT4M",
  "supply": [
    { "@type": "HowToSupply", "name": "15 g medium-fine ground coffee" },
    { "@type": "HowToSupply", "name": "250 g water at 94 °C" }
  ],
  "step": [
    { "@type": "HowToStep", "name": "Rinse", "text": "Rinse the paper filter with hot water and discard the water." },
    { "@type": "HowToStep", "name": "Bloom", "text": "Pour 40 g of water over the grounds and wait 30 seconds." },
    { "@type": "HowToStep", "name": "Pour", "text": "Add the rest of the water in slow circles, finishing by 2:30." }
  ]
}
```

Google dropped HowTo rich results in September 2023; the markup still describes the page to other consumers.

## LocalBusiness (a physical location)

```json
{
  "@context": "https://schema.org",
  "@type": "CafeOrCoffeeShop",
  "@id": "https://larkspur.example/visit/#alder-street",
  "name": "Larkspur Café, Alder Street",
  "url": "https://larkspur.example/visit/",
  "image": "https://larkspur.example/img/alder-street-front.jpg",
  "telephone": "+1-503-555-0142",
  "priceRange": "$",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "418 SE Alder St",
    "addressLocality": "Portland",
    "addressRegion": "OR",
    "postalCode": "97214",
    "addressCountry": "US"
  },
  "geo": { "@type": "GeoCoordinates", "latitude": 45.5188, "longitude": -122.6589 },
  "openingHoursSpecification": [
    { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "07:00", "closes": "16:00" },
    { "@type": "OpeningHoursSpecification", "dayOfWeek": ["Saturday", "Sunday"], "opens": "08:00", "closes": "15:00" }
  ]
}
```

Use the most specific `LocalBusiness` subtype that fits; `LocalBusiness` itself is the fallback. Common ones:

- Food and drink: `CafeOrCoffeeShop`, `Bakery`, `Restaurant`, `BarOrPub`
- Retail: `Store`, `BookStore`, `ClothingStore`, `ElectronicsStore`
- Health and care: `Dentist`, `MedicalClinic`, `Physician`, `HealthAndBeautyBusiness`
- Lodging: `Hotel`, `LodgingBusiness`

## Event (workshops, conferences, webinars, concerts)

```json
{
  "@context": "https://schema.org",
  "@type": "Event",
  "name": "Saturday cupping: washed vs natural Ethiopians",
  "description": "Taste six coffees side by side with our head roaster.",
  "image": "https://larkspur.example/img/cupping-table.jpg",
  "startDate": "2027-02-13T10:00:00-08:00",
  "endDate": "2027-02-13T11:30:00-08:00",
  "eventStatus": "https://schema.org/EventScheduled",
  "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
  "location": {
    "@type": "Place",
    "name": "Larkspur Roastery",
    "address": {
      "@type": "PostalAddress",
      "streetAddress": "2210 NW Raleigh St",
      "addressLocality": "Portland",
      "addressRegion": "OR",
      "postalCode": "97210",
      "addressCountry": "US"
    }
  },
  "performer": { "@type": "Person", "name": "Tomás Reyes" },
  "organizer": { "@id": "https://larkspur.example/#org" },
  "offers": {
    "@type": "Offer",
    "url": "https://larkspur.example/events/cupping-2027-02-13",
    "price": "25.00",
    "priceCurrency": "USD",
    "availability": "https://schema.org/InStock",
    "validFrom": "2027-01-04T09:00:00-08:00"
  }
}
```

`eventAttendanceMode` takes one of three values:

- `OfflineEventAttendanceMode`: attendees come to `location`, a `Place`.
- `OnlineEventAttendanceMode`: `location` is a `VirtualLocation` with the stream `url`.
- `MixedEventAttendanceMode`: `location` lists both a `Place` and a `VirtualLocation`.

A postponed or cancelled event keeps its page and changes `eventStatus` to `EventPostponed`, `EventRescheduled` or `EventCancelled`.

## Review (a page that reviews one item)

```json
{
  "@context": "https://schema.org",
  "@type": "Review",
  "itemReviewed": {
    "@type": "Product",
    "name": "Hario V60 dripper, size 02",
    "image": "https://larkspur.example/img/v60-02.jpg"
  },
  "reviewRating": { "@type": "Rating", "ratingValue": "4", "worstRating": "1", "bestRating": "5" },
  "author": { "@type": "Person", "name": "Mira Okafor" },
  "datePublished": "2026-08-30",
  "reviewBody": "Fast and forgiving once the grind is right; the plastic version holds heat better than the glass one."
}
```

Use this for an editorial review page. Reviews shown on a product page belong inside that `Product` as `review` entries.

## AggregateRating (a rating summary without individual reviews)

```json
{
  "@context": "https://schema.org",
  "@type": "Product",
  "name": "Roaster's Choice subscription",
  "aggregateRating": {
    "@type": "AggregateRating",
    "ratingValue": "4.8",
    "worstRating": "1",
    "bestRating": "5",
    "ratingCount": "1340",
    "reviewCount": "386"
  }
}
```

`ratingCount` counts every star rating; `reviewCount` counts only ratings with written text. An `AggregateRating` always sits inside the item it rates.

## VideoObject (pages whose main content is a video)

```json
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": "Dialing in espresso in five shots",
  "description": "Adjust grind, dose and yield until the shot tastes balanced.",
  "thumbnailUrl": "https://larkspur.example/video/dial-in-thumb.jpg",
  "uploadDate": "2026-05-12T14:00:00-07:00",
  "duration": "PT4M12S",
  "contentUrl": "https://larkspur.example/video/dial-in.mp4",
  "embedUrl": "https://larkspur.example/embed/dial-in"
}
```

`duration` uses ISO 8601 (`PT4M12S` is 4 minutes 12 seconds).

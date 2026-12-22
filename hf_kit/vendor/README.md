# Vendored GSAP 3.15.0

`gsap.min.js` and `CustomEase.min.js` are the unmodified `dist/` files of the npm package `gsap@3.15.0`
(the exact version the delivered reels were rendered with, previously loaded from cdn.jsdelivr.net).
`Reel.write()` copies them into `work/<slug>/hf/assets/` so renders do not depend on a CDN.

License: GSAP "Standard No Charge" license, https://gsap.com/standard-license (free, incl. commercial use).
Copyright GreenSock. To update: `npm pack gsap@<version>`, copy the two files, bump GSAP_VERSION in brand.py.

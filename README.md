# Peanut Wants to Know

The website for the *Peanut Wants to Know* picture books by Peanut's Dad: **https://peanutwantstoknow.com**

- `docs/` is the live website. GitHub Pages publishes this folder. Don't edit it by hand, because it's rebuilt.
- `build.py` holds the book details and page text, and builds `docs/` from `src/` (styles, script, images).
  Run `python3 build.py` after any change.
- `src/site.js` has the settings to fill in at launch: Amazon links for each book and the form endpoints.
- `gen_map.py` and `map_template.html` build the Map of Wonder version (kept for later, not published).

© Peanut's Dad Books.

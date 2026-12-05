# Carousel kit (flat + felt-texture style, 4:5 Instagram/TikTok/Facebook carousels)

Setup in a fresh workspace:
    cp -r carousel-kit proj && cd proj && npm i playwright && (npx playwright install chromium || true)
Write main.part (copy example_well_main.part as a template), then:
    cat lib2.part main.part > body2.js && python3 build.py && node --check scenes.js
    for i in 0 1 2 3 4 5 6; do node still_v.js $PWD /tmp/st $i:1; done
    python3 crop.py /tmp/st slides/<name> 7

Rules (from Matthew):
- 6-8 slides, 1080x1350. Design inside layout y 190..1090 (720 wide). Ground line at y 1010.
- Slide 1 = an intriguing question hook (the user asked for this). Last slide = payoff line, "Save this for later.", "Send it to someone who ...", SABBATH MEDITATION.
- Helpers: LAB/HEAD/BODY text, FIG({robe,hood,band,fb(beard color),hair,sash,look,arm}), JESUS(id) (classic: long brown hair, beard, white robe, red sash), SHEEP, plus WELL/CAMEL/WOMAN/JAR/PDOTS(i) in the example. Each slide is one scene; wrap illustrations in the 1.28 scale group as in the example.
- No em dashes. Culture-appropriate dress. Arms natural length. Every quote and fact verified (reuse the verified caption of the source video).
- Post to instagram (type POST, isAiGenerated true), facebook (type POST), tiktok (photo mode, autoAddMusic true, isAigc true, commercialContentOwnBrand true) at 7 PM ET via Metricool blogId 6815294. Images go to carousels/ in this repo; use raw.githubusercontent.com URLs.

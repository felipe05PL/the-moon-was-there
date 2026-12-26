# The Moon Was There

When was a painted night sky real? This project looks for paintings that show a real Moon over a real place, computes every night on which that sky was visible, and says plainly when the answer is "we cannot tell".

**The website: https://felipe05pl.github.io/the-moon-was-there/**

It is an independent project by one person, made with AI. The question and the rules of evidence came first; AI did the searching, the reading and the measuring at a scale one person could not reach; ordinary astronomy code computed every date.

It is static and makes no requests to other servers. The `gh-pages` branch holds the built pages.

## How it works

1. `catalogo/` builds a catalogue from Wikidata and open museum collections and downloads public-domain images.
2. `criba/` ranks images with a local vision model. A second AI model then labels every picture on contact sheets. No person has checked all the labels.
3. `casos/fichas/` holds one JSON file per painting: where the painter stood, the measured direction, the window of dates, other clues, and a source for each fact. Assumptions are marked.
   For the later batches a second AI reader looked for places and documents (`agentes/`), and the main one checked each picture before accepting a case.
4. `motor/` computes the nights. Error margins are fixed in `motor/margenes.json` before any date is seen, and later changes are logged.
5. `casos/noches/` asks the opposite question about battles, fires and shipwrecks whose night is known: is the painted Moon the one that was there? Two AI readers described the pictures without knowing the event.
6. `examen/` tests the method on paintings that others had already dated.
7. `web/` turns all of it into pages.

## Rebuild

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m motor.fechar van-gogh-moonrise
.venv/bin/python web/build.py
```

The images and the catalogue (`datos/`) are not in this branch, so a rebuild needs them downloaded first. Code comments and some working notes are in Spanish.

## Credits

Dating paintings by their sky is the work of others, above all Donald Olson and his colleagues at Texas State University. Dates first proposed by someone else are marked as theirs. Ephemeris: Astronomy Engine (MIT). Stars: Yale Bright Star Catalogue. Coastlines: Natural Earth. Typefaces: Old Standard and Hanken Grotesk (OFL).

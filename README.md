# Sito di Nicolò Parrino

Sito statico fatto con **Hugo**, con un editor visuale (**Decap CMS**) all'indirizzo `/admin`.
Tutto gratuito e open source.

## 1. Installare (una volta sola)

| | Hugo (obbligatorio) | Node.js (per l'editor) |
|---|---|---|
| Windows | `winget install Hugo.Hugo.Extended` | `winget install OpenJS.NodeJS.LTS` |
| macOS | `brew install hugo` | `brew install node` |
| Linux | `sudo snap install hugo` | dal gestore pacchetti, oppure https://nodejs.org |

Controllo: `hugo version` e `node --version` nel terminale devono rispondere.

## 2. Vedere il sito sul proprio computer

- Windows: doppio clic su `avvia.bat`
- macOS / Linux: `./avvia.sh` dal terminale, dentro questa cartella

Poi nel browser:
- **sito**: http://localhost:1313/
- **editor**: http://localhost:1313/admin/ → pulsante *Work with local repository*

Ogni modifica (dall'editor o a mano nei file) si vede subito nel browser. Il sito è visibile solo a te finché non lo pubblichi.

## 3. Dove stanno i contenuti

| Cosa | File | Nell'editor |
|---|---|---|
| Intestazione, email, link | `data/profile.yaml` | Site sections → Header and links |
| Fasce (terrazzi) | `data/bands.yaml` | Site sections → Bands |
| Pubblicazioni scelte | `data/papers.yaml` | Site sections → Selected papers |
| Note brevi | `content/thoughts/*.md` | Ideas I care about (notes) |
| Articoli del blog | `content/blog/*.md` | Thoughts that deserve writing down (blog) |
| Metodi | `data/methods.yaml` | Site sections → How I read deformation |
| Percorso, CV | `data/path.yaml` | Site sections → Academic and research path |
| Note in fondo | `data/about.yaml` | Site sections → About this page |

**Scrivere un articolo del blog**: in *Thoughts that deserve writing down (blog)* → *New Post*. Il più recente compare per primo. Il terrazzo del blog compare in home solo dopo il primo articolo.

**Scrivere una nota breve**: in *Ideas I care about (notes)* → *New Note*. Se il campo *Article* resta vuoto compare solo la nota in home; se lo riempi, il titolo diventa un link alla pagina dell'articolo.

**Aggiungere un terrazzo**: segui i passaggi in [NUOVO_TERRAZZO.md](NUOVO_TERRAZZO.md).

**Loghi dei link**: metti il file in `static/img/` e scrivi il percorso (es. `/img/orcid.svg`) nel campo *Logo*; senza logo compare la sigla.

## 4. Pubblicare su GitHub Pages (quando sei pronto)

Segui la lista in [PUBBLICARE.md](PUBBLICARE.md). L'editor `/admin` resta solo sul tuo computer: non va pubblicato.

## 5. Grafica

- Stile: `assets/css/main.css`; struttura: `layouts/`.
- Isolinee, mare e bosco sono immagini in `static/img/`, generate da `tools/` (Python + numpy): `python tools/gen_land.py static/img` e `python tools/gen_sea.py static/img`.
- Simbolo del sito: `static/img/icon.svg`; copie per browser vecchi e iPhone: `static/favicon.ico`, `static/apple-touch-icon.png`.
- Musica: `static/audio/jazz.mp3` ("Jazz" di lnplusmusic, Pixabay). Si avvia e si ferma con Alt + J (Option + J sul Mac) o dal pulsante in *About this page*.

# Come aggiungere un nuovo terrazzo

Un terrazzo è fatto di tre pezzi:

1. una **cartella** con gli articoli;
2. una **fascia** che la mostra in home;
3. una **voce nell'editor** per scriverci.

L'esempio crea un terrazzo "Field notes" nella cartella `fieldwork`. Per un altro argomento cambia `fieldwork` (minuscolo, senza spazi) e `Field notes` ovunque compaiono.

## 1. La cartella

Crea `content/fieldwork/` con dentro un file `_index.md`:

```yaml
---
title: Field notes
---
```

## 2. La fascia

Aggiungi in fondo a `data/bands.yaml`, con gli stessi rientri delle altre fasce:

```yaml
  - key: fieldwork
    label: Field notes
    eye: MIS 11 · ~400 kyr
    type: posts
    section: fieldwork
    color: "#FBF8EF"
    light: "#FDFCF8"
    line: "#A9C4C3"
    dashed: true
    contours: "230"
```

| Campo | Cosa fa |
|---|---|
| `key` | nome interno, diverso per ogni fascia |
| `label` | titolo della fascia |
| `eye` | etichetta della linea di costa, a destra |
| `type` | `posts` = elenco di articoli |
| `section` | nome della cartella creata al passo 1 |
| `color`, `light` | colore di fondo e colore chiaro in alto |
| `line`, `dashed` | colore della linea di costa; `true` = tratteggiata |
| `contours` | isolinee di sfondo: `coast`, `"125"`, `"230"` o `woods` |
| `open` | facoltativo; `true` = fascia aperta all'arrivo sulla pagina (una sola) |

L'ordine nel file è l'ordine nella pagina. Per l'ultima fascia lascia `color: "#FBF8EF"`, così sfuma bene nella parte finale.

## 3. La voce nell'editor

In `static/admin/config.yml` incolla questo subito prima della riga `  - name: site`:

```yaml
  - name: fieldwork
    label: Field notes
    label_singular: Field note
    folder: content/fieldwork
    create: true
    slug: "{{slug}}"
    fields:
      - {label: Title, name: title, widget: string}
      - {label: Category, name: category, widget: string}
      - {label: Summary (shown on the home page), name: summary, widget: text}
      - {label: Order, name: weight, widget: number, value_type: int}
      - {label: Date, name: date, widget: datetime, required: false}
      - {label: Article (leave empty for a note without its own page), name: body, widget: markdown, required: false}
```

## 4. Scrivere il primo articolo

1. Avvia il sito con `./avvia.sh` (Windows: `avvia.bat`), se non è già acceso.
2. Apri o ricarica http://localhost:1313/admin/: a sinistra compare *Field notes*.
3. Crea una nuova nota e compila i campi. *Order* decide la posizione: 1 è la prima.
4. Premi *Publish → Publish now*. In locale salva solo sul tuo computer.
5. Controlla il risultato su http://localhost:1313/.

Se *Article* resta vuoto, in home compare solo la nota; se lo riempi, il titolo diventa un link alla pagina dell'articolo.

## 5. Aggiornare la frase in home

Il campo `guide` in `data/profile.yaml` elenca le linee di costa (oggi MIS 5.5, MIS 7.5 e MIS 9): aggiungi quella nuova.

## Se qualcosa non va

- **Il sito dà errore**: quasi sempre sono i rientri. Nei file `.yaml` e `.yml` si usano spazi, mai tabulazioni. Un'altra causa: una copia di sicurezza lasciata in `data/` (per esempio `bands.yaml.bak`); tienila fuori da quella cartella.
- **La fascia compare ma è vuota**: `section` deve essere identico al nome della cartella, e la cartella deve contenere almeno un articolo oltre a `_index.md`.
- **La voce non compare nell'editor**: ricarica la pagina `/admin/`.

Per togliere un terrazzo, cancella la fascia (passo 2) e la voce nell'editor (passo 3). Gli articoli spariscono dalla home ma restano raggiungibili al loro indirizzo finché non elimini anche la cartella.

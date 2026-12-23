# Pubblicare il sito: cose da ricordare

**Decisione presa: l'editor `/admin` resta solo sul nostro computer.** Si scrive in locale, poi si caricano le modifiche su GitHub. Online `/admin` non deve esistere, quindi non serve configurare l'accesso GitHub (OAuth).

## Prima di pubblicare

Il sito è già su GitHub, in un repository **privato**: https://github.com/nicolaidea/sito_web

- [ ] In `hugo.toml` sostituire `USERNAME` con `nicolaidea`.
- [ ] Creare il file di pubblicazione in `.github/workflows/`: **oggi manca**, e senza il sito non va online.
- [ ] In quel file, subito dopo il comando `hugo`, aggiungere la riga che toglie l'editor dal sito pubblicato:

  ```bash
  rm -rf public/admin
  ```

- [ ] Rileggere i testi: rendendo pubblico il repository, chiunque può leggere anche bozze, versioni vecchie dei file e l'email usata nei commit.
- [ ] Attivare la verifica in due passaggi sull'account GitHub: chi entra lì può modificare il sito.

## Pubblicare

1. Nel repository: *Settings → General*, cambiare il nome in `nicolaidea.github.io`. Con un altro nome il sito finirebbe in una sottocartella e alcune immagini non si vedrebbero.
2. In fondo alla stessa pagina: *Change visibility → Public*. Con un account GitHub gratuito le Pages richiedono un repository pubblico.
3. *Settings → Pages → Source: GitHub Actions*.
4. Caricare le modifiche fatte qui sopra.

## Subito dopo

- [ ] `https://nicolaidea.github.io/` si apre.
- [ ] `https://nicolaidea.github.io/admin/` dà **pagina non trovata (404)**. Se si apre l'editor, manca la riga `rm -rf public/admin`.

## Da lì in poi

1. Avviare il sito con `./avvia.sh` (Windows: `avvia.bat`).
2. Scrivere su http://localhost:1313/admin/.
3. Controllare su http://localhost:1313/.
4. Salvare e caricare le modifiche (dal terminale, in questa cartella): il sito online si aggiorna da solo.

   ```bash
   git add -A
   git commit -m "Cosa ho cambiato"
   git push
   ```

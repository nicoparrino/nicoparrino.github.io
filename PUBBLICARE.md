# Pubblicare il sito: cose da ricordare

**Decisione presa: l'editor `/admin` resta solo sul nostro computer.** Si scrive in locale, poi si caricano le modifiche su GitHub. Online `/admin` non deve esistere, quindi non serve configurare l'accesso GitHub (OAuth).

## Prima di pubblicare

Indirizzo scelto: **https://nicoparrino.github.io** (già scritto in `hugo.toml`). Per ora il sito è su GitHub in un repository **privato**, `sito_web`.

Il file che pubblica il sito è pronto: `.github/workflows/pubblica.yml`. Genera il sito, toglie l'editor (`rm -rf public/admin`) e lo mette online. Nel repository privato non fa nulla.

- [ ] Rileggere i testi: il repository del sito sarà pubblico, quindi chiunque può leggere anche bozze e versioni vecchie dei file.
- [ ] Attivare la verifica in due passaggi sull'account GitHub: chi entra lì può modificare il sito.

## Pubblicare

Si usa un repository **nuovo**, non si rende pubblico `sito_web`: lì è ancora leggibile il primo commit, con la Gmail.

1. Creare su GitHub un repository pubblico **vuoto** chiamato `nicoparrino.github.io`. Con un altro nome il sito finirebbe in una sottocartella e alcune immagini non si vedrebbero.
2. Caricarci il sito, dal terminale in questa cartella:

   ```bash
   git remote set-url origin https://github.com/nicoparrino/nicoparrino.github.io.git
   git push -u origin main
   ```

3. Nel nuovo repository: *Settings → Pages → Source: GitHub Actions*. Poi *Actions → Pubblica il sito → Run workflow* (il primo tentativo, partito prima di questa impostazione, può risultare fallito).
4. Quando il sito funziona, cancellare il vecchio `sito_web`: *Settings → General → Delete this repository*.

## Subito dopo

- [ ] `https://nicoparrino.github.io/` si apre.
- [ ] `https://nicoparrino.github.io/admin/` dà **pagina non trovata (404)**. Se si apre l'editor, in `pubblica.yml` manca la riga `rm -rf public/admin`.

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

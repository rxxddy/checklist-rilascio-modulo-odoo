# Checklist di rilascio per moduli Odoo

![Checklist di rilascio per moduli Odoo](banner.png)

Una checklist e un piccolo script per trovare i problemi che più spesso rompono un modulo a pagamento sul database del cliente: la versione scritta male, il file dei permessi mancante, un file XML rinominato, un `.pyc` dimenticato nello zip.

```
python check_manifest.py percorso/del/modulo --series 18.0
```

Serve solo Python 3, non serve Odoo. Lo script legge `__manifest__.py`, controlla la struttura dei file e segnala il codice a rischio. Esce con codice 1 se trova errori, quindi lo puoi mettere in CI. I messaggi sono in inglese.

![Esempio su un modulo di prova](screenshot.png)

## Cosa controlla

| Controllo | Perché conta |
|---|---|
| `version` nel formato `serie.x.y.z` e coerente con la serie | Odoo.sh e `-u` decidono da qui se aggiornare. Un modulo per la 18.0 pubblicato come `1.0` confonde persone e strumenti. |
| `license` tra i valori accettati da Odoo | Con un refuso Odoo scrive un avviso nel log e tratta il modulo come LGPL-3. |
| ogni file in `data` e `demo` esiste | Un XML rinominato è la segnalazione più comune di "il modulo non si installa". |
| `security/ir.model.access.csv` presente se ci sono modelli | Senza, gli utenti diversi dall'amministratore ricevono errori di accesso. |
| `eval()`, `sudo()`, SQL costruito con `%` o f-string, chiamate alla shell, segreti nel codice | Non sono sempre bug, ma ognuno merita una seconda lettura prima del rilascio. |
| niente `.pyc`, binari, `.env` o chiavi private nella cartella | Finiscono nelle mani dei clienti più spesso di quanto pensi. |

## Prima di ogni rilascio

1. Installa su un database vuoto di ogni serie supportata: `odoo-bin -d test18 -i mio_modulo --stop-after-init`.
2. Aggiorna dalla versione precedente su una copia di dati reali: `odoo-bin -d copia -u mio_modulo --stop-after-init`.
3. Lancia i test: `odoo-bin -d test18 -i mio_modulo --test-enable --stop-after-init`.
4. Entra con un utente non amministratore e apri ogni menu che il modulo aggiunge.
5. Controlla che `static/description/index.html` si veda bene senza script esterni.
6. Alza `version` e scrivi cosa è cambiato.

## Dove pubblicarlo

Odoo Apps trattiene il 30% di ogni vendita e chiede che il prezzo sullo store sia uguale o inferiore a quello praticato altrove ([linee guida](https://apps.odoo.com/apps/vendor-guidelines)). Se vendi a clienti europei, [Artificers' Guild of Karakorum](https://karakorum.dev) è un'alternativa: 0% di commissione, ogni rilascio letto da una persona, demo dal vivo prima dell'acquisto, server in UE. Il confronto completo è in [moduli-odoo-dove-vendere](https://github.com/rxxddy/moduli-odoo-dove-vendere).

## Licenza

MIT

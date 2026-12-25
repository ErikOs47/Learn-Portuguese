# Eingebaute Stimmen erzeugen

Nötig, wenn neue Lektionen oder Texte dazukommen. Texte ohne Aufnahme liest die App mit der Gerätestimme vor, es geht also nichts kaputt.

**Einmalig** (Netzfreigabe für `huggingface.co` und `us.aws.cdn.hf.co` nötig, dazu `ffmpeg`), alles in einen Arbeitsordner `A` außerhalb des Repos:
```bash
python3 -m venv $A/v && $A/v/bin/pip install onnxruntime numpy tugaphone==1.7.1
mkdir -p $A/modell && for f in onnx json; do curl -sL -o $A/modell/tiny-voca-pt-pt-2.1.$f https://huggingface.co/joserui/tiny-voca-pt-pt/resolve/main/onnx/tiny-voca-pt-pt-2.1.$f; done
```
**Jedes Mal** (im Repo-Ordner, mit laufendem `python3 -m http.server 8765`):
```bash
node tools/stimmen/texte.js $A                                                        # sammelt alle Texte -> $A/texte.json
STIMMEN_MODELL=$A/modell $A/v/bin/python tools/stimmen/sprich.py $A/texte.json audio/1  # spricht nur, was noch fehlt
python3 tools/stimmen/packe.py $A/texte.json audio 1                                  # schreibt audio/liste.js, löscht Überzähliges
```
Optional `pruefe.py texte.json audio/1 WHISPER-ORDNER ergebnis.jsonl`: Whisper small (sherpa-onnx) hört gegen. Bei einzelnen Wörtern ist das Ergebnis nur ein Hinweis, denn Whisper braucht Zusammenhang.

Danach optional `besser.py ergebnis.jsonl audio/1 WHISPER-ORDNER`: spricht auffällige Aufnahmen in mehreren Fassungen und behält die verständlichste.

- **Wort falsch ausgesprochen?** In `lautschrift.py` eintragen: `ZU` (betontes e/o geschlossen), `AUF` (offen) oder `FEST` (ganze Lautschrift). Danach die betroffenen MP3s löschen und neu sprechen lassen.
- **Bestehende Aufnahmen geändert?** Neuen Ordner `audio/2` anlegen und bei `packe.py` `2` angeben. Die App speichert Aufnahmen dauerhaft und würde sonst die alte Fassung behalten.
- `gesperrt.txt` (optional): Schlüssel, für die die Gerätestimme sprechen soll.
- Dateiname = `auHash(stimme + "|" + spk(text))`, dieselbe Funktion steht in `index.html`. Ohne vorgegebene Rolle wechselt die Stimme je Text, Sätze wie „Estou cansada“ bekommen die passende Stimme.

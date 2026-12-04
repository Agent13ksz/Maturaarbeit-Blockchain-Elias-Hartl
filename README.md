Entwicklung und Untersuchung einer Blockchain – Maturaarbeit von Elias Hartl

Version 1 – Mining und Experimente
Im Ordner (./blockchain_20261020/) liegt die Grundversion. Jede Texteingabe im Terminal wird in einem neuen Block gespeichert. Die zwei Skripte zu den Experimenten untersuchen, wie sich der Schwierigkeitsgrad auf die Miningzeit und die Anzahl der Hashversuche auswirkt. Experiment-Miningzeit.py zählt die Nonce ab null hoch. Experiment-Miningzeit-Zufall.py wählt sie bei jedem Versuch zufällig. Beide Skripte überschreiben beim Start die Datei results.csv im aktuellen Ordner.

Version 2 – Konten und Überweisungen
Die Version im Ordner (./blockchain_2_20261127/) ergänzt die Blockchain um Konten. Alice startet mit 100 Coins, Bob mit 0. Mit "senden" lässt sich eine Überweisung erfassen. Das Programm prüft, ob das Guthaben ausreicht. "saldo" zeigt die Kontostände an, "ende" beendet das Programm. Mit python tests.py lässt sich prüfen, wie die Blockchain auf die nachträgliche Änderung eines Blocks und das anschliessende erneute Mining reagiert.


Beide Versionen benötigen Python 3 und verwenden nur die Standardbibliothek. Zum Starten im Terminal in den gewünschten Codeordner wechseln und diesen Befehl ausführen.
python main.py

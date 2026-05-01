# MediaPipe Hand Landmarks Dokumentation

Diese Dokumentation hilft Ihnen dabei, die MediaPipe Hand-Landmarks (Punkte und Striche) präzise zu benennen, damit Sie mir genau beschreiben können, welche Fingerzustände was bedeuten.

## Dokumente Übersicht

### 1. [HAND_LANDMARKS_REFERENCE.md](HAND_LANDMARKS_REFERENCE.md)
**Vollständige Referenz aller 21 Landmark-Punkte**
- Liste aller Punkte mit Beschreibungen
- Alle Verbindungen (Striche) zwischen Punkten
- Finger-Segmente erklärt
- Häufige Gesten und betroffene Punkte

**Verwenden Sie diese Datei für:**
- Nachschlagen von Punkt-Namen
- Verstehen der Handstruktur
- Finden von Verbindungen zwischen Punkten

### 2. [HAND_LANDMARKS_VISUAL.txt](HAND_LANDMARKS_VISUAL.txt)
**Visuelles ASCII-Art Diagramm**
- Grafische Darstellung aller 21 Punkte
- Visualisierung der Verbindungen
- Diagramme für verschiedene Fingerzustände
- Winkel- und Abstandsbeschreibungen

**Verwenden Sie diese Datei für:**
- Visuelles Verständnis der Handstruktur
- Schnelle Referenz beim Beschreiben von Gesten
- Verstehen von Winkeln und Abständen

### 3. [NAMING_CONVENTIONS.md](NAMING_CONVENTIONS.md)
**Benennungskonventionen**
- Format-Regeln für Punkt-Namen
- Format-Regeln für Strich-Namen
- Format-Regeln für Segment-Namen
- Alternative einfache Namen (Deutsch)
- Best Practices

**Verwenden Sie diese Datei für:**
- Lernen der korrekten Benennung
- Verstehen der Format-Regeln
- Finden von alternativen Namen

### 4. [PRACTICAL_EXAMPLES.md](PRACTICAL_EXAMPLES.md)
**Praktische Beispiele**
- 15 konkrete Beispiele für häufige Gesten
- Wie man Fingerzustände beschreibt
- Vergleich zwischen verschiedenen Zuständen
- Fehlerbeschreibungen

**Verwenden Sie diese Datei für:**
- Lernen durch Beispiele
- Verstehen, wie man Zustände beschreibt
- Inspiration für eigene Beschreibungen

## Schnellstart

### Schritt 1: Verstehen Sie die Struktur
Lesen Sie zuerst [HAND_LANDMARKS_REFERENCE.md](HAND_LANDMARKS_REFERENCE.md), um alle 21 Punkte kennenzulernen.

### Schritt 2: Sehen Sie die Visualisierung
Schauen Sie sich [HAND_LANDMARKS_VISUAL.txt](HAND_LANDMARKS_VISUAL.txt) an, um die Handstruktur visuell zu verstehen.

### Schritt 3: Lernen Sie die Benennung
Lesen Sie [NAMING_CONVENTIONS.md](NAMING_CONVENTIONS.md), um die Format-Regeln zu lernen.

### Schritt 4: Üben Sie mit Beispielen
Schauen Sie sich [PRACTICAL_EXAMPLES.md](PRACTICAL_EXAMPLES.md) an, um zu sehen, wie man Zustände beschreibt.

## Häufige Verwendungsfälle

### "Wie beschreibe ich einen gestreckten Finger?"
Siehe [PRACTICAL_EXAMPLES.md](PRACTICAL_EXAMPLES.md) - Beispiel 1

### "Wie benenne ich einen Strich?"
Siehe [NAMING_CONVENTIONS.md](NAMING_CONVENTIONS.md) - Abschnitt "Striche/Verbindungen benennen"

### "Welche Punkte gehören zu welchem Finger?"
Siehe [HAND_LANDMARKS_REFERENCE.md](HAND_LANDMARKS_REFERENCE.md) - Tabelle "Alle 21 Landmark-Punkte"

### "Wie visualisiere ich die Handstruktur?"
Siehe [HAND_LANDMARKS_VISUAL.txt](HAND_LANDMARKS_VISUAL.txt) - ASCII-Art Diagramm

## Wichtige Begriffe

- **Landmark:** Ein einzelner Punkt auf der Hand (z.B. `INDEX_TIP`)
- **Verbindung/Strich:** Eine Linie zwischen zwei Punkten (z.B. `INDEX_MCP_zu_INDEX_PIP`)
- **Segment:** Ein Teil eines Fingers zwischen zwei Gelenken (z.B. `INDEX_BASIS_SEGMENT`)
- **MCP:** Metacarpophalangeal Joint (Basis-Gelenk eines Fingers)
- **PIP:** Proximal Interphalangeal Joint (Mittelgelenk eines Fingers)
- **DIP:** Distal Interphalangeal Joint (Endgelenk eines Fingers)
- **TIP:** Fingerspitze

## Beispiel-Kommunikation

**Sie sagen:**
"Wenn der Zeigefinger gestreckt ist, sollte `INDEX_TIP` weit von `INDEX_MCP` entfernt sein und der Strich `INDEX_BASIS_SEGMENT` sollte lang sein."

**Ich verstehe:**
- Punkt 8 (`INDEX_TIP`) sollte einen großen Abstand zu Punkt 5 (`INDEX_MCP`) haben
- Die Verbindung zwischen Punkt 5 und Punkt 6 (`INDEX_MCP` → `INDEX_PIP`) sollte lang sein
- Der Finger ist gestreckt, wenn diese Bedingungen erfüllt sind

## Nächste Schritte

1. Lesen Sie alle Dokumente durch
2. Üben Sie, Fingerzustände mit den Benennungskonventionen zu beschreiben
3. Verwenden Sie die Beispiele als Vorlage für Ihre eigenen Beschreibungen
4. Fragen Sie mich, wenn etwas unklar ist!

Diese Dokumentation ermöglicht präzise Kommunikation über Fingerzustände! 🎯





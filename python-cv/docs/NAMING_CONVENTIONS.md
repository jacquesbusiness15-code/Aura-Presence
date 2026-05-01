# Benennungskonventionen für MediaPipe Hand Landmarks

Dieses Dokument beschreibt die standardisierten Benennungskonventionen für die Kommunikation über Hand-Landmarks.

## Format-Regeln

### 1. Punkte benennen

**Format:** `[FINGER]_[TEIL]`

**Komponenten:**
- `[FINGER]`: `THUMB`, `INDEX`, `MIDDLE`, `RING`, `PINKY`, oder `WRIST`
- `[TEIL]`: `CMC`, `MCP`, `PIP`, `DIP`, `IP`, `TIP`

**Beispiele:**
- `INDEX_TIP` = Zeigefinger-Spitze
- `MIDDLE_PIP` = Mittelfinger-Mittelgelenk
- `THUMB_MCP` = Daumen-Mittelgelenk
- `WRIST` = Handgelenk (kein Finger-Präfix)

**Regeln:**
- Verwenden Sie Großbuchstaben für technische Namen
- Unterstriche trennen Finger und Teil
- `WRIST` hat kein Präfix

### 2. Striche/Verbindungen benennen

**Format Option 1:** `[PUNKT1]_zu_[PUNKT2]`
**Format Option 2:** `[FINGER]_[SEGMENT]`

**Beispiele Format 1:**
- `WRIST_zu_INDEX_MCP` = Strich vom Handgelenk zur Zeigefinger-Basis
- `INDEX_MCP_zu_INDEX_PIP` = Strich von Zeigefinger-Basis zum Mittelgelenk
- `INDEX_PIP_zu_INDEX_DIP` = Strich vom Zeigefinger-Mittelgelenk zum Endgelenk
- `INDEX_DIP_zu_INDEX_TIP` = Strich vom Zeigefinger-Endgelenk zur Spitze

**Beispiele Format 2:**
- `INDEX_BASIS_SEGMENT` = Strich INDEX_MCP → INDEX_PIP
- `MIDDLE_MITTEL_SEGMENT` = Strich MIDDLE_PIP → MIDDLE_DIP
- `RING_SPITZEN_SEGMENT` = Strich RING_DIP → RING_TIP

**Regeln:**
- Verwenden Sie `_zu_` als Verbindungswort
- Verwenden Sie `_SEGMENT` für Finger-Segmente
- Großbuchstaben für technische Namen

### 3. Finger-Segmente benennen

**Format:** `[FINGER]_[SEGMENT]`

**Segmente:**
- `BASIS_SEGMENT` = Von MCP zu PIP (Basis-Segment)
- `MITTEL_SEGMENT` = Von PIP zu DIP (Mittel-Segment)
- `SPITZEN_SEGMENT` = Von DIP zu TIP (Spitzen-Segment)

**Beispiele:**
- `INDEX_BASIS_SEGMENT` = Strich INDEX_MCP → INDEX_PIP
- `MIDDLE_MITTEL_SEGMENT` = Strich MIDDLE_PIP → MIDDLE_DIP
- `RING_SPITZEN_SEGMENT` = Strich RING_DIP → RING_TIP
- `THUMB_BASIS_SEGMENT` = Strich THUMB_CMC → THUMB_MCP

**Regeln:**
- Segmente werden immer mit `_SEGMENT` enden
- Basis-Segment geht von MCP zu PIP (bei Daumen: CMC zu MCP)
- Mittel-Segment geht von PIP zu DIP (bei Daumen: MCP zu IP)
- Spitzen-Segment geht von DIP zu TIP (bei Daumen: IP zu TIP)

## Alternative einfache Namen (Deutsch)

Falls technische Namen zu kompliziert sind, können Sie diese deutschen Namen verwenden:

### Punkte

| Technischer Name | Einfacher Name |
|-----------------|----------------|
| `WRIST` | `Handgelenk` |
| `THUMB_CMC` | `Daumen_Basis` |
| `THUMB_MCP` | `Daumen_Mittelgelenk` |
| `THUMB_IP` | `Daumen_Zwischengelenk` |
| `THUMB_TIP` | `Daumen_Spitze` |
| `INDEX_MCP` | `Zeigefinger_Basis` |
| `INDEX_PIP` | `Zeigefinger_Mittelgelenk` |
| `INDEX_DIP` | `Zeigefinger_Endgelenk` |
| `INDEX_TIP` | `Zeigefinger_Spitze` |
| `MIDDLE_MCP` | `Mittelfinger_Basis` |
| `MIDDLE_PIP` | `Mittelfinger_Mittelgelenk` |
| `MIDDLE_DIP` | `Mittelfinger_Endgelenk` |
| `MIDDLE_TIP` | `Mittelfinger_Spitze` |
| `RING_MCP` | `Ringfinger_Basis` |
| `RING_PIP` | `Ringfinger_Mittelgelenk` |
| `RING_DIP` | `Ringfinger_Endgelenk` |
| `RING_TIP` | `Ringfinger_Spitze` |
| `PINKY_MCP` | `Kleiner_Finger_Basis` |
| `PINKY_PIP` | `Kleiner_Finger_Mittelgelenk` |
| `PINKY_DIP` | `Kleiner_Finger_Endgelenk` |
| `PINKY_TIP` | `Kleiner_Finger_Spitze` |

### Striche

| Technischer Name | Einfacher Name |
|-----------------|----------------|
| `WRIST_zu_INDEX_MCP` | `Handgelenk_zu_Zeigefinger_Basis` |
| `INDEX_MCP_zu_INDEX_PIP` | `Zeigefinger_Basis_zu_Mittelgelenk` |
| `INDEX_PIP_zu_INDEX_DIP` | `Zeigefinger_Mittelgelenk_zu_Endgelenk` |
| `INDEX_DIP_zu_INDEX_TIP` | `Zeigefinger_Endgelenk_zu_Spitze` |
| `INDEX_BASIS_SEGMENT` | `Zeigefinger_Basis_Segment` |
| `INDEX_MITTEL_SEGMENT` | `Zeigefinger_Mittel_Segment` |
| `INDEX_SPITZEN_SEGMENT` | `Zeigefinger_Spitzen_Segment` |

## Verwendung in Sätzen

### Beschreibung von Punkten

**Format:** "Der Punkt `[NAME]` ist..."

**Beispiele:**
- "Der Punkt `INDEX_TIP` ist weit von `INDEX_MCP` entfernt"
- "Wenn `THUMB_TIP` nahe bei `INDEX_MCP` ist..."
- "Der Punkt `MIDDLE_PIP` sollte bei gestrecktem Finger ausgerichtet sein"

### Beschreibung von Strichen

**Format:** "Der Strich `[NAME]` ist..." oder "Die Verbindung `[NAME]` ist..."

**Beispiele:**
- "Der Strich `INDEX_MCP_zu_INDEX_PIP` sollte lang sein, wenn der Finger gestreckt ist"
- "Die Verbindung `INDEX_BASIS_SEGMENT` ist kurz bei gekrümmtem Finger"
- "Der Strich `THUMB_TIP_zu_INDEX_MCP` zeigt die Daumen-Position an"

### Beschreibung von Winkeln

**Format:** "Der Winkel zwischen `[PUNKT1]`, `[PUNKT2]` und `[PUNKT3]` ist..."

**Beispiele:**
- "Der Winkel zwischen `INDEX_PIP`, `INDEX_DIP` und `INDEX_TIP` sollte groß sein bei gestrecktem Finger"
- "Der Winkel zwischen `MIDDLE_MCP`, `MIDDLE_PIP` und `MIDDLE_DIP` ist klein bei gekrümmtem Finger"

### Beschreibung von Abständen

**Format:** "Der Abstand zwischen `[PUNKT1]` und `[PUNKT2]` ist..."

**Beispiele:**
- "Der Abstand zwischen `INDEX_TIP` und `INDEX_MCP` ist groß bei gestrecktem Finger"
- "Der Abstand zwischen `THUMB_TIP` und `WRIST` ist klein, wenn der Daumen gekrümmt ist"

## Häufige Muster

### Gestreckter Finger

**Punkte:**
- `[FINGER]_TIP` ist weit von `[FINGER]_MCP` entfernt

**Striche:**
- `[FINGER]_BASIS_SEGMENT` ist lang
- `[FINGER]_MITTEL_SEGMENT` ist lang
- `[FINGER]_SPITZEN_SEGMENT` ist lang

**Winkel:**
- Winkel zwischen `[FINGER]_PIP`, `[FINGER]_DIP`, `[FINGER]_TIP` ist groß (>150°)

### Halb gekrümmter Finger

**Punkte:**
- `[FINGER]_TIP` ist mittelweit von `[FINGER]_MCP` entfernt

**Striche:**
- Alle Segmente sind mittellang

**Winkel:**
- Winkel zwischen `[FINGER]_PIP`, `[FINGER]_DIP`, `[FINGER]_TIP` ist mittel (90°-150°)

### Vollständig gekrümmter Finger (Faust)

**Punkte:**
- `[FINGER]_TIP` ist sehr nahe bei `[FINGER]_MCP`

**Striche:**
- Alle Segmente sind kurz

**Winkel:**
- Winkel zwischen `[FINGER]_PIP`, `[FINGER]_DIP`, `[FINGER]_TIP` ist klein (<90°)

## Best Practices

1. **Konsistenz:** Verwenden Sie immer die gleiche Benennung innerhalb einer Beschreibung
2. **Klarheit:** Verwenden Sie technische Namen für Präzision, einfache Namen für Verständlichkeit
3. **Vollständigkeit:** Beschreiben Sie sowohl Punkte als auch Striche für vollständige Beschreibung
4. **Kontext:** Geben Sie immer den Finger an (`INDEX`, `MIDDLE`, etc.)

## Beispiele für vollständige Beschreibungen

### Beispiel 1: Gestreckter Zeigefinger

"Wenn der Zeigefinger gestreckt ist:
- Der Punkt `INDEX_TIP` ist weit von `INDEX_MCP` entfernt
- Der Strich `INDEX_BASIS_SEGMENT` ist lang
- Der Strich `INDEX_MITTEL_SEGMENT` ist lang
- Der Strich `INDEX_SPITZEN_SEGMENT` ist lang
- Der Winkel zwischen `INDEX_PIP`, `INDEX_DIP` und `INDEX_TIP` ist groß (>150°)"

### Beispiel 2: Gekrümmter Daumen

"Wenn der Daumen zur Handfläche zeigt:
- Der Punkt `THUMB_TIP` ist nahe bei `WRIST` oder `INDEX_MCP`
- Der Strich `THUMB_BASIS_SEGMENT` zeigt zur Handfläche
- Der Abstand zwischen `THUMB_TIP` und `WRIST` ist klein"

### Beispiel 3: Faust (alle Finger gekrümmt)

"Wenn alle Finger eine Faust bilden:
- Alle `TIP`-Punkte (`INDEX_TIP`, `MIDDLE_TIP`, `RING_TIP`, `PINKY_TIP`) sind nahe bei ihren `MCP`-Punkten
- Alle Segmente aller Finger sind kurz/gekrümmt
- Die Abstände zwischen allen `TIP`- und `MCP`-Punkten sind klein"

Diese Konventionen ermöglichen präzise Kommunikation über Fingerzustände!





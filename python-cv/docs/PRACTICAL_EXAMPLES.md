# Praktische Beispiele: Hand-Landmarks Benennung

Diese Datei enthält konkrete Beispiele, wie Sie die Benennungskonventionen verwenden können, um mir Fingerzustände zu beschreiben.

## Beispiel 1: Gestreckter Zeigefinger

**Beschreibung:**
"Wenn der Zeigefinger vollständig gestreckt ist..."

**Verwendung der Benennung:**
- **Punkte:** `INDEX_TIP` ist weit von `INDEX_MCP` entfernt
- **Striche:** 
  - `INDEX_BASIS_SEGMENT` (INDEX_MCP → INDEX_PIP) ist lang
  - `INDEX_MITTEL_SEGMENT` (INDEX_PIP → INDEX_DIP) ist lang
  - `INDEX_SPITZEN_SEGMENT` (INDEX_DIP → INDEX_TIP) ist lang
- **Winkel:** Der Winkel zwischen `INDEX_PIP`, `INDEX_DIP` und `INDEX_TIP` ist groß (>150°)
- **Abstand:** Der Abstand zwischen `INDEX_TIP` und `INDEX_MCP` ist groß

**Alternative einfache Beschreibung:**
"Wenn `Zeigefinger_Spitze` weit von `Zeigefinger_Basis` entfernt ist und alle `Zeigefinger_Segmente` lang sind..."

## Beispiel 2: Halb gekrümmter Mittelfinger

**Beschreibung:**
"Wenn der Mittelfinger halb gekrümmt ist..."

**Verwendung der Benennung:**
- **Punkte:** `MIDDLE_TIP` ist mittelweit von `MIDDLE_MCP` entfernt
- **Striche:**
  - `MIDDLE_BASIS_SEGMENT` ist mittellang
  - `MIDDLE_MITTEL_SEGMENT` ist mittellang
  - `MIDDLE_SPITZEN_SEGMENT` ist mittellang
- **Winkel:** Der Winkel zwischen `MIDDLE_PIP`, `MIDDLE_DIP` und `MIDDLE_TIP` ist mittel (90°-150°)

## Beispiel 3: Vollständig gekrümmter Finger (Faust)

**Beschreibung:**
"Wenn alle Finger eine Faust bilden..."

**Verwendung der Benennung:**
- **Punkte:** 
  - `INDEX_TIP` ist sehr nahe bei `INDEX_MCP`
  - `MIDDLE_TIP` ist sehr nahe bei `MIDDLE_MCP`
  - `RING_TIP` ist sehr nahe bei `RING_MCP`
  - `PINKY_TIP` ist sehr nahe bei `PINKY_MCP`
  - `THUMB_TIP` ist sehr nahe bei `THUMB_MCP`
- **Striche:** Alle Segmente aller Finger sind kurz/gekrümmt
- **Abstände:** Alle Abstände zwischen `TIP`- und `MCP`-Punkten sind sehr klein

**Alternative Beschreibung:**
"Wenn alle `TIP`-Punkte nahe bei ihren `MCP`-Punkten sind und alle Segmente kurz sind..."

## Beispiel 4: Daumen zur Handfläche

**Beschreibung:**
"Wenn der Daumen zur Handfläche zeigt..."

**Verwendung der Benennung:**
- **Punkte:** `THUMB_TIP` ist nahe bei `WRIST` oder `INDEX_MCP`
- **Striche:** `THUMB_BASIS_SEGMENT` (THUMB_CMC → THUMB_MCP) zeigt zur Handfläche
- **Abstand:** Der Abstand zwischen `THUMB_TIP` und `WRIST` ist klein
- **Position:** `THUMB_TIP` liegt zwischen `WRIST` und `INDEX_MCP`

## Beispiel 5: Daumen nach außen (gestreckt)

**Beschreibung:**
"Wenn der Daumen nach außen gestreckt ist..."

**Verwendung der Benennung:**
- **Punkte:** `THUMB_TIP` ist weit von `WRIST` entfernt
- **Striche:**
  - `THUMB_BASIS_SEGMENT` ist lang
  - `THUMB_MITTEL_SEGMENT` ist lang
  - `THUMB_SPITZEN_SEGMENT` ist lang
- **Abstand:** Der Abstand zwischen `THUMB_TIP` und `THUMB_MCP` ist groß
- **Richtung:** `THUMB_TIP` zeigt weg von der Handfläche

## Beispiel 6: Zeigefinger und Mittelfinger gestreckt (Cursor-Geste)

**Beschreibung:**
"Wenn Zeigefinger und Mittelfinger gestreckt sind (für Cursor-Bewegung)..."

**Verwendung der Benennung:**
- **Zeigefinger:**
  - `INDEX_TIP` ist weit von `INDEX_MCP` entfernt
  - Alle `INDEX_*_SEGMENT` Striche sind lang
- **Mittelfinger:**
  - `MIDDLE_TIP` ist weit von `MIDDLE_MCP` entfernt
  - Alle `MIDDLE_*_SEGMENT` Striche sind lang
- **Beide Finger:** Die Abstände `INDEX_TIP` zu `INDEX_MCP` und `MIDDLE_TIP` zu `MIDDLE_MCP` sind groß

## Beispiel 7: Zeigefinger gekrümmt (Klick-Geste)

**Beschreibung:**
"Wenn der Zeigefinger gekrümmt ist (für Linksklick)..."

**Verwendung der Benennung:**
- **Punkte:** `INDEX_TIP` ist nahe bei `INDEX_MCP`
- **Striche:**
  - `INDEX_BASIS_SEGMENT` ist kurz/gekrümmt
  - `INDEX_MITTEL_SEGMENT` ist kurz/gekrümmt
  - `INDEX_SPITZEN_SEGMENT` ist kurz/gekrümmt
- **Winkel:** Der Winkel zwischen `INDEX_PIP`, `INDEX_DIP` und `INDEX_TIP` ist klein (<90°)
- **Abstand:** Der Abstand zwischen `INDEX_TIP` und `INDEX_MCP` ist klein

## Beispiel 8: Mittelfinger gekrümmt (Rechtsklick-Geste)

**Beschreibung:**
"Wenn der Mittelfinger gekrümmt ist (für Rechtsklick)..."

**Verwendung der Benennung:**
- **Punkte:** `MIDDLE_TIP` ist nahe bei `MIDDLE_MCP`
- **Striche:** Alle `MIDDLE_*_SEGMENT` Striche sind kurz/gekrümmt
- **Winkel:** Der Winkel zwischen `MIDDLE_PIP`, `MIDDLE_DIP` und `MIDDLE_TIP` ist klein
- **Abstand:** Der Abstand zwischen `MIDDLE_TIP` und `MIDDLE_MCP` ist klein

## Beispiel 9: Daumen und Zeigefinger parallel (Scroll-Geste)

**Beschreibung:**
"Wenn Daumen und Zeigefinger parallel nach oben zeigen (für Scrollen)..."

**Verwendung der Benennung:**
- **Daumen:**
  - `THUMB_TIP` ist weit von `THUMB_MCP` entfernt
  - `THUMB_TIP` zeigt in die gleiche Richtung wie `INDEX_TIP`
- **Zeigefinger:**
  - `INDEX_TIP` ist weit von `INDEX_MCP` entfernt
  - `INDEX_TIP` zeigt in die gleiche Richtung wie `THUMB_TIP`
- **Parallelität:** Der Strich `THUMB_TIP_zu_INDEX_TIP` ist lang und beide zeigen in die gleiche Richtung
- **Abstände:** Beide `TIP`-Punkte sind weit von ihren `MCP`-Punkten entfernt

## Beispiel 10: Ringfinger und Kleiner Finger gekrümmt

**Beschreibung:**
"Wenn Ringfinger und Kleiner Finger gekrümmt sind..."

**Verwendung der Benennung:**
- **Ringfinger:**
  - `RING_TIP` ist nahe bei `RING_MCP`
  - Alle `RING_*_SEGMENT` Striche sind kurz
- **Kleiner Finger:**
  - `PINKY_TIP` ist nahe bei `PINKY_MCP`
  - Alle `PINKY_*_SEGMENT` Striche sind kurz
- **Beide Finger:** Die Abstände zwischen `TIP`- und `MCP`-Punkten sind klein

## Beispiel 11: Komplexe Geste - "OK-Zeichen"

**Beschreibung:**
"Wenn Daumen und Zeigefinger einen Kreis bilden (OK-Zeichen)..."

**Verwendung der Benennung:**
- **Daumen:**
  - `THUMB_TIP` ist nahe bei `INDEX_TIP`
  - `THUMB_TIP` bildet einen Kreis mit `INDEX_TIP`
- **Zeigefinger:**
  - `INDEX_TIP` ist nahe bei `THUMB_TIP`
  - `INDEX_TIP` bildet einen Kreis mit `THUMB_TIP`
- **Abstand:** Der Abstand zwischen `THUMB_TIP` und `INDEX_TIP` ist sehr klein
- **Form:** Die Punkte `THUMB_TIP` und `INDEX_TIP` bilden zusammen einen Kreis

## Beispiel 12: Hand von verschiedenen Seiten

**Beschreibung:**
"Wenn ich die Hand von der Seite zeige..."

**Verwendung der Benennung:**
- **Wichtig:** Die relativen Abstände zwischen Punkten bleiben gleich, unabhängig von der Handorientierung
- **Punkte:** Die Positionen der Punkte relativ zueinander bleiben konsistent
- **Striche:** Die Längen der Striche relativ zur Handgröße bleiben gleich
- **Beispiel:** `INDEX_TIP` zu `INDEX_MCP` Abstand sollte immer groß sein bei gestrecktem Finger, egal von welcher Seite

## Beispiel 13: Präzise Beschreibung für Code-Anpassung

**Beschreibung für Entwickler:**
"Wenn der Zeigefinger gestreckt ist, sollte:
- `INDEX_TIP` (Punkt 8) einen großen Abstand zu `INDEX_MCP` (Punkt 5) haben
- Der Strich `INDEX_MCP_zu_INDEX_PIP` (5 → 6) sollte lang sein
- Der Strich `INDEX_PIP_zu_INDEX_DIP` (6 → 7) sollte lang sein
- Der Strich `INDEX_DIP_zu_INDEX_TIP` (7 → 8) sollte lang sein
- Der Winkel zwischen den Punkten 6, 7 und 8 sollte >150° sein"

## Beispiel 14: Vergleich zwischen Zuständen

**Beschreibung:**
"Unterschied zwischen gestreckt und gekrümmt:"

**Gestreckt:**
- `INDEX_TIP` zu `INDEX_MCP` Abstand: **groß**
- `INDEX_BASIS_SEGMENT` Länge: **lang**
- Winkel INDEX_PIP-INDEX_DIP-INDEX_TIP: **groß** (>150°)

**Gekrümmt:**
- `INDEX_TIP` zu `INDEX_MCP` Abstand: **klein**
- `INDEX_BASIS_SEGMENT` Länge: **kurz**
- Winkel INDEX_PIP-INDEX_DIP-INDEX_TIP: **klein** (<90°)

## Beispiel 15: Fehlerbeschreibung

**Beschreibung eines Problems:**
"Das System erkennt den Zeigefinger als gestreckt, obwohl er gekrümmt ist. In diesem Fall:
- `INDEX_TIP` ist tatsächlich nahe bei `INDEX_MCP` (sollte gekrümmt bedeuten)
- Aber der Strich `INDEX_PIP_zu_INDEX_DIP` wird als lang erkannt (falsch)
- Der Winkel zwischen `INDEX_PIP`, `INDEX_DIP` und `INDEX_TIP` wird als groß erkannt (falsch)"

Diese Beispiele zeigen, wie Sie die Benennungskonventionen verwenden können, um präzise zu kommunizieren!





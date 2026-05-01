# MediaPipe Hand Landmarks Referenz

Diese Dokumentation beschreibt alle 21 Landmark-Punkte, die MediaPipe auf einer Hand erkennt, sowie die Verbindungen (Striche) zwischen ihnen.

## Übersicht

MediaPipe erkennt **21 Landmark-Punkte** pro Hand, die die Anatomie der Hand nachbilden. Diese Punkte werden durch **Verbindungslinien** (Striche) miteinander verbunden, um die Handstruktur zu visualisieren.

## Alle 21 Landmark-Punkte

### Handgelenk

| Index | Name | Beschreibung |
|-------|------|--------------|
| 0 | `WRIST` | Handgelenk - zentraler Punkt, von dem alle Finger ausgehen |

### Daumen (THUMB)

| Index | Name | Beschreibung |
|-------|------|--------------|
| 1 | `THUMB_CMC` | Daumen-Basis (Carpometacarpal Joint) - Verbindung zur Handwurzel |
| 2 | `THUMB_MCP` | Daumen-Mittelgelenk (Metacarpophalangeal Joint) - Hauptgelenk des Daumens |
| 3 | `THUMB_IP` | Daumen-Zwischengelenk (Interphalangeal Joint) - einziges Gelenk im Daumen |
| 4 | `THUMB_TIP` | Daumen-Spitze - äußerster Punkt des Daumens |

### Zeigefinger (INDEX)

| Index | Name | Beschreibung |
|-------|------|--------------|
| 5 | `INDEX_MCP` | Zeigefinger-Basis (Metacarpophalangeal Joint) - Verbindung zur Handfläche |
| 6 | `INDEX_PIP` | Zeigefinger-Mittelgelenk (Proximal Interphalangeal Joint) - erstes Fingergelenk |
| 7 | `INDEX_DIP` | Zeigefinger-Endgelenk (Distal Interphalangeal Joint) - zweites Fingergelenk |
| 8 | `INDEX_TIP` | Zeigefinger-Spitze - äußerster Punkt des Zeigefingers |

### Mittelfinger (MIDDLE)

| Index | Name | Beschreibung |
|-------|------|--------------|
| 9 | `MIDDLE_MCP` | Mittelfinger-Basis (Metacarpophalangeal Joint) - Verbindung zur Handfläche |
| 10 | `MIDDLE_PIP` | Mittelfinger-Mittelgelenk (Proximal Interphalangeal Joint) |
| 11 | `MIDDLE_DIP` | Mittelfinger-Endgelenk (Distal Interphalangeal Joint) |
| 12 | `MIDDLE_TIP` | Mittelfinger-Spitze - äußerster Punkt des Mittelfingers |

### Ringfinger (RING)

| Index | Name | Beschreibung |
|-------|------|--------------|
| 13 | `RING_MCP` | Ringfinger-Basis (Metacarpophalangeal Joint) |
| 14 | `RING_PIP` | Ringfinger-Mittelgelenk (Proximal Interphalangeal Joint) |
| 15 | `RING_DIP` | Ringfinger-Endgelenk (Distal Interphalangeal Joint) |
| 16 | `RING_TIP` | Ringfinger-Spitze - äußerster Punkt des Ringfingers |

### Kleiner Finger (PINKY)

| Index | Name | Beschreibung |
|-------|------|--------------|
| 17 | `PINKY_MCP` | Kleiner Finger-Basis (Metacarpophalangeal Joint) |
| 18 | `PINKY_PIP` | Kleiner Finger-Mittelgelenk (Proximal Interphalangeal Joint) |
| 19 | `PINKY_DIP` | Kleiner Finger-Endgelenk (Distal Interphalangeal Joint) |
| 20 | `PINKY_TIP` | Kleiner Finger-Spitze - äußerster Punkt des kleinen Fingers |

## Verbindungen (Striche)

Die folgenden Verbindungen werden zwischen den Landmarks gezeichnet:

### Daumen-Verbindungen
- `WRIST` → `THUMB_CMC` (0 → 1)
- `THUMB_CMC` → `THUMB_MCP` (1 → 2)
- `THUMB_MCP` → `THUMB_IP` (2 → 3)
- `THUMB_IP` → `THUMB_TIP` (3 → 4)

### Zeigefinger-Verbindungen
- `WRIST` → `INDEX_MCP` (0 → 5)
- `INDEX_MCP` → `INDEX_PIP` (5 → 6)
- `INDEX_PIP` → `INDEX_DIP` (6 → 7)
- `INDEX_DIP` → `INDEX_TIP` (7 → 8)

### Mittelfinger-Verbindungen
- `WRIST` → `MIDDLE_MCP` (0 → 9)
- `MIDDLE_MCP` → `MIDDLE_PIP` (9 → 10)
- `MIDDLE_PIP` → `MIDDLE_DIP` (10 → 11)
- `MIDDLE_DIP` → `MIDDLE_TIP` (11 → 12)

### Ringfinger-Verbindungen
- `WRIST` → `RING_MCP` (0 → 13)
- `RING_MCP` → `RING_PIP` (13 → 14)
- `RING_PIP` → `RING_DIP` (14 → 15)
- `RING_DIP` → `RING_TIP` (15 → 16)

### Kleiner Finger-Verbindungen
- `WRIST` → `PINKY_MCP` (0 → 17)
- `PINKY_MCP` → `PINKY_PIP` (17 → 18)
- `PINKY_PIP` → `PINKY_DIP` (18 → 19)
- `PINKY_DIP` → `PINKY_TIP` (19 → 20)

### Handfläche-Verbindungen
- `INDEX_MCP` → `MIDDLE_MCP` (5 → 9)
- `MIDDLE_MCP` → `RING_MCP` (9 → 13)
- `RING_MCP` → `PINKY_MCP` (13 → 17)

## Finger-Segmente

Jeder Finger (außer Daumen) besteht aus 3 Segmenten:

### Basis-Segment
- Verbindung von `MCP` zu `PIP`
- Beispiel: `INDEX_MCP` → `INDEX_PIP` = `INDEX_BASIS_SEGMENT`

### Mittel-Segment
- Verbindung von `PIP` zu `DIP`
- Beispiel: `INDEX_PIP` → `INDEX_DIP` = `INDEX_MITTEL_SEGMENT`

### Spitzen-Segment
- Verbindung von `DIP` zu `TIP`
- Beispiel: `INDEX_DIP` → `INDEX_TIP` = `INDEX_SPITZEN_SEGMENT`

### Daumen-Segmente
Der Daumen hat eine andere Struktur:
- `THUMB_CMC` → `THUMB_MCP` = Daumen-Basis-Segment
- `THUMB_MCP` → `THUMB_IP` = Daumen-Mittel-Segment
- `THUMB_IP` → `THUMB_TIP` = Daumen-Spitzen-Segment

## Benennungskonventionen

### Punkte benennen

**Format:** `[FINGER]_[TEIL]`

**Beispiele:**
- `INDEX_TIP` = Zeigefinger-Spitze
- `MIDDLE_PIP` = Mittelfinger-Mittelgelenk
- `THUMB_MCP` = Daumen-Mittelgelenk
- `WRIST` = Handgelenk

**Alternative einfache Namen:**
- `Daumen_Spitze` = THUMB_TIP
- `Zeigefinger_Spitze` = INDEX_TIP
- `Mittelfinger_Basis` = MIDDLE_MCP
- `Ringfinger_Mittelgelenk` = RING_PIP
- `Kleiner_Finger_Spitze` = PINKY_TIP

### Striche/Verbindungen benennen

**Format:** `[PUNKT1]_zu_[PUNKT2]` oder `[FINGER]_[SEGMENT]`

**Beispiele:**
- `WRIST_zu_INDEX_MCP` = Strich vom Handgelenk zur Zeigefinger-Basis
- `INDEX_MCP_zu_INDEX_PIP` = Strich von Zeigefinger-Basis zum Mittelgelenk
- `INDEX_PIP_zu_INDEX_DIP` = Strich vom Zeigefinger-Mittelgelenk zum Endgelenk
- `INDEX_DIP_zu_INDEX_TIP` = Strich vom Zeigefinger-Endgelenk zur Spitze

**Alternative einfache Namen:**
- `Zeigefinger_Basis_zu_Mittelgelenk` = INDEX_MCP → INDEX_PIP
- `Mittelfinger_Mittelgelenk_zu_Spitze` = MIDDLE_PIP → MIDDLE_TIP
- `Daumen_Basis_zu_Spitze` = THUMB_CMC → THUMB_TIP

### Finger-Segmente benennen

**Format:** `[FINGER]_[SEGMENT]`

**Segmente:**
- `BASIS_SEGMENT` = Von MCP zu PIP (Basis-Segment)
- `MITTEL_SEGMENT` = Von PIP zu DIP (Mittel-Segment)
- `SPITZEN_SEGMENT` = Von DIP zu TIP (Spitzen-Segment)

**Beispiele:**
- `INDEX_BASIS_SEGMENT` = Strich INDEX_MCP → INDEX_PIP
- `MIDDLE_MITTEL_SEGMENT` = Strich MIDDLE_PIP → MIDDLE_DIP
- `RING_SPITZEN_SEGMENT` = Strich RING_DIP → RING_TIP

## Häufige Gesten und betroffene Punkte

### Gestreckter Finger
**Betroffene Punkte:**
- `TIP` ist weit von `MCP` entfernt
- Alle Gelenke (`PIP`, `DIP`) sind ausgerichtet

**Betroffene Striche:**
- Alle Segmente (`BASIS_SEGMENT`, `MITTEL_SEGMENT`, `SPITZEN_SEGMENT`) sind lang/gestreckt

**Beispiel für Zeigefinger:**
- `INDEX_TIP` ist weit von `INDEX_MCP` entfernt
- `INDEX_BASIS_SEGMENT`, `INDEX_MITTEL_SEGMENT`, `INDEX_SPITZEN_SEGMENT` sind alle lang

### Gekrümmter Finger (halb gekrümmt)
**Betroffene Punkte:**
- `TIP` ist näher zu `MCP` als bei gestrecktem Finger
- Gelenke sind teilweise gebeugt

**Betroffene Striche:**
- Segmente sind mittellang, nicht vollständig gestreckt

### Vollständig gekrümmter Finger (Faust)
**Betroffene Punkte:**
- `TIP` ist sehr nahe bei `MCP`
- Alle Gelenke sind stark gebeugt

**Betroffene Striche:**
- Alle Segmente sind kurz/gekrümmt

### Daumen zur Handfläche
**Betroffene Punkte:**
- `THUMB_TIP` ist nahe bei `WRIST` oder `INDEX_MCP`
- `THUMB_MCP` zeigt zur Handfläche

**Betroffene Striche:**
- `THUMB_BASIS_SEGMENT` zeigt zur Handfläche

### Daumen nach außen (gestreckt)
**Betroffene Punkte:**
- `THUMB_TIP` ist weit von `WRIST` entfernt
- `THUMB_MCP` zeigt nach außen

**Betroffene Striche:**
- Alle Daumen-Segmente sind lang/gestreckt

## Verwendung für Kommunikation

Wenn Sie mir einen Fingerzustand beschreiben möchten, verwenden Sie diese Namen:

**Beispiele:**
- "Wenn `INDEX_TIP` weit von `INDEX_MCP` entfernt ist, ist der Zeigefinger gestreckt"
- "Wenn `THUMB_TIP` nahe bei `INDEX_MCP` ist, ist der Daumen gekrümmt"
- "Wenn alle `TIP`-Punkte nahe bei ihren `MCP`-Punkten sind, bilden die Finger eine Faust"
- "Der Strich `INDEX_MCP_zu_INDEX_PIP` sollte lang sein, wenn der Finger gestreckt ist"
- "Der Winkel zwischen `INDEX_PIP`, `INDEX_DIP` und `INDEX_TIP` sollte groß sein bei gestrecktem Finger"

Diese Benennung ermöglicht präzise Kommunikation über Fingerzustände!





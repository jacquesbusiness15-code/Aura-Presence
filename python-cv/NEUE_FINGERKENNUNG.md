# Neue Orientierungsunabhängige Fingererkennungs-Architektur

## Implementierung Abgeschlossen ✅

Die neue Fingererkennungslogik wurde erfolgreich implementiert und basiert auf zwei fundamentalen, orientierungsunabhängigen Metriken:

1. **Palm Plane Distance**: Abstand der Fingerspitze zur Handflächenebene
2. **Local Curl Angle**: Gelenk-Winkel im lokalen Hand-Koordinatensystem

## Was wurde geändert?

### 1. Neue Geometrie-Funktionen (`utils/geometry.py`)
- `compute_palm_plane()`: Berechnet Ebene durch die 4 MCP-Gelenke
- `distance_point_to_plane()`: Signed distance von Punkt zu Ebene
- `build_hand_coordinate_system()`: Lokales Hand-Koordinatensystem
- `compute_joint_angle_in_local_frame()`: Winkel im lokalen Frame

### 2. Kalibrierungs-System (`calibration.py`)
- **FingerCalibration** Klasse sammelt Messungen für gestreckte und gekrümmte Finger
- Berechnet adaptive Schwellenwerte basierend auf individuellen Handgrößen
- Verwendet Sicherheitspuffer (1.5 Standardabweichungen)

### 3. Neugeschriebener FingerDetector (`gesture_engine.py`)
**Alte Methoden entfernt:**
- `compute_extension_ratio()` ❌
- `compute_pip_angle()` ❌
- `compute_tip_to_wrist_ratio()` ❌
- Voting-Logik mit 3 ungenauen Metriken ❌

**Neue Methoden:**
- `compute_palm_plane_distance()`: Orientierungsunabhängige Distanzmessung
- `compute_local_curl_angle()`: Winkel im Hand-Frame
- `compute_finger_metrics()`: Beide Metriken auf einmal
- `set_calibration()`: Setzt kalibrierte Schwellenwerte

### 4. Kalibrierungssequenz (`main.py`)
- **Phase 1** (60 Frames): Hand GESTRECKT zeigen
- **Phase 2** (60 Frames): FAUST machen
- Automatische Schwellenwert-Berechnung
- Nur beim ersten Start nötig

### 5. Config-Updates (`config.json`)
**Entfernt:**
- Alle `finger_curl_*` Schwellenwerte (werden jetzt kalibriert)
- Alle `thumb_curl_*` Schwellenwerte (werden jetzt kalibriert)

**Hinzugefügt:**
- `calibration_frames_per_state: 60`
- `calibration_safety_margin: 1.5`
- `palm_plane_min_valid_distance: -0.5`
- `palm_plane_max_valid_distance: 0.5`

## Wie es funktioniert

### Palm Plane Distance
```
Handflächenebene (definiert durch 4 MCP-Gelenke)
          |
          |  Fingerspitze (gestreckt)
          |  ↑ +0.15
----------|------------------ Ebene
          |  ↓ -0.02
          |  Fingerspitze (gekrümmt)
```
- **Gestreckt**: Fingerspitze weit ÜBER der Ebene (positiv)
- **Gekrümmt**: Fingerspitze UNTER oder NAH an der Ebene (negativ/klein)
- **Vorteil**: Funktioniert aus JEDEM Kamerawinkel!

### Local Curl Angle
```
Lokales Hand-Koordinatensystem:
  Y-Achse: Handgelenk → Mittelfinger-MCP
  Z-Achse: Normal zur Handfläche
  X-Achse: Quer über die Handfläche
  
Winkel wird relativ zu diesem System gemessen:
  180° = Finger vollständig gestreckt
  90°  = Finger halb gekrümmt  
  0°   = Finger vollständig gekrümmt (Faust)
```

### Majority Vote
Beide Metriken stimmen ab:
- **Beide sagen EXTENDED** → EXTENDED ✓
- **Beide sagen FULLY_CURLED** → FULLY_CURLED ✓
- **Eine sagt HALF_CURLED** → Vertraue der anderen Metrik
- **Widerspruch** → HALF_CURLED (konservativ)

## Kalibrierung durchführen

### Schritt-für-Schritt:

1. **Programm starten**
   ```bash
   cd python-cv
   venv\Scripts\activate
   python src/main.py
   ```

2. **Phase 1: Gestreckte Hand**
   - Alle Finger KOMPLETT ausstrecken
   - Hand IN DER MITTE des Kamerabilds halten
   - 60 Frames lang (2 Sekunden) RUHIG halten
   - Das Fenster zeigt "KALIBRIERUNG 1/2" und Fortschritt

3. **Phase 2: Faust**
   - Alle Finger zu einer FESTEN FAUST krümmen
   - Hand IN DER MITTE des Kamerabilds halten
   - 60 Frames lang (2 Sekunden) RUHIG halten
   - Das Fenster zeigt "KALIBRIERUNG 2/2" und Fortschritt

4. **Fertig!**
   - System berechnet Schwellenwerte
   - Schwellenwerte werden im Terminal ausgegeben
   - Normale Gestenerkennung startet

### Wichtig!
- **Hand MUSS erkannt werden** (mindestens 20 von 60 Frames)
- Wenn "KEINE HAND ERKANNT!" angezeigt wird → Hand neu positionieren
- Bei Fehlschlag: Programm neustarten und erneut versuchen
- Kalibrierung ist NUR EINMAL beim ersten Start nötig

## Debug-Ausgabe

Im Terminal sehen Sie jetzt:
```
[I] PD=0.123 LA=145° (exte/exte) [M] PD=0.118 LA=152° (exte/exte) -> EXTE
```

- **PD** = Palm Distance (Abstand zur Ebene)
- **LA** = Local Angle (Winkel im lokalen Frame)
- **(exte/exte)** = Beide Metriken stimmen für "extended"
- **-> EXTE** = Finaler Zustand nach Temporal Smoothing

## Erwartetes Ergebnis

Nach erfolgreicher Kalibrierung:

✅ **Faust wird erkannt aus ALLEN Winkeln:**
- Knöchel zur Kamera → FULLY_CURLED
- Handfläche zur Kamera → FULLY_CURLED
- Seite zur Kamera → FULLY_CURLED
- Schräg gedreht → FULLY_CURLED

✅ **Gestreckte Finger werden erkannt aus ALLEN Winkeln:**
- Von oben → EXTENDED
- Von unten → EXTENDED
- Von der Seite → EXTENDED

## Vorteile der neuen Architektur

1. **Orientierungsunabhängig**: Basiert auf 3D-Geometrie, nicht 2D-Projektionen
2. **Robust**: Lokales Koordinatensystem ist unabhängig von Kamera
3. **Adaptiv**: Passt sich an individuelle Handgröße an
4. **Zuverlässig**: 2 fundamentale Metriken statt 3 ungenaue
5. **Wissenschaftlich fundiert**: Plane-Point-Distance + Lokale Winkel

## Troubleshooting

### "Kalibrierung fehlgeschlagen - nicht genug Samples"
→ Hand war nicht durchgehend im Bild sichtbar
→ Lösung: Programm neustarten, Hand näher an Kamera, besser beleuchten

### "KEINE HAND ERKANNT" während Kalibrierung
→ Hand zu weit weg oder schlechte Beleuchtung
→ Lösung: Hand 20-30cm von Kamera entfernt halten

### Finger werden nach Kalibrierung falsch erkannt
→ Kalibrierung war nicht korrekt (Hand bewegt, falscher Zustand)
→ Lösung: Kalibrierung wiederholen (eventuell: Config löschen und neu starten)

## Datei-Änderungen

**Geändert:**
- ✅ `python-cv/src/utils/geometry.py` (7 neue Funktionen)
- ✅ `python-cv/src/gesture_engine.py` (Kompletter Neuaufbau)
- ✅ `python-cv/src/main.py` (Kalibrierungs-Integration)
- ✅ `python-cv/config.json` (Config-Updates)

**Neu erstellt:**
- ✅ `python-cv/src/calibration.py` (Kalibrierungs-Manager)

**Status:** Implementierung abgeschlossen, bereit zum Testen!



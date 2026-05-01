# Test-Anleitung für Aura Presence Cursor Control

## Vorbereitung

1. **Virtual Environment erstellen:**
```bash
cd python-cv
python -m venv venv
```

2. **Virtual Environment aktivieren:**
```bash
# Windows PowerShell:
venv\Scripts\activate

# Windows CMD:
venv\Scripts\activate.bat
```

3. **Dependencies installieren:**
```bash
pip install -r requirements.txt
```

## Test 1: Dry-Run Mode (SICHER)

**Zweck:** Testen ob Handerkennung funktioniert, OHNE echten Cursor zu bewegen.

```bash
python src/main.py
```

**Erwartetes Verhalten:**
- ✅ Video-Fenster öffnet sich
- ✅ Zeige deine Hand vor der Kamera
- ✅ Grüne Landmarks erscheinen auf deiner Hand
- ✅ Strecke nur den Zeigefinger aus
- ✅ Im Terminal erscheinen: `[DRY-RUN] Cursor → (x, y)`
- ✅ Dein echter Cursor bewegt sich NICHT

**Unten im Video-Fenster sollte stehen:** `Mode: DRY-RUN (safe)`

**Wenn das funktioniert → Test 1 bestanden! ✅**

## Test 2: Live Mode (ACHTUNG!)

**Zweck:** Testen ob echter Cursor gesteuert wird.

**⚠️ VORSICHT:** Jetzt wird dein ECHTER System-Cursor bewegt!

1. **App läuft bereits im Dry-Run Mode**
2. **Drücke die `D`-Taste** im Video-Fenster
3. **Im Terminal erscheint:** `🔄 Dry-Run Mode: AUS (LIVE!)`
4. **Unten im Video-Fenster steht jetzt:** `Mode: LIVE MODE` (ROT)

**Erwartetes Verhalten:**
- ✅ Zeigefinger ausstrecken
- ✅ Dein ECHTER Cursor bewegt sich mit deinem Zeigefinger!
- ✅ Bewegung ist flüssig (nicht ruckartig)
- ✅ Cursor folgt deiner Hand-Position

**Zum Deaktivieren:**
- Drücke erneut `D` → zurück zu Dry-Run Mode
- Oder drücke `Q` → Beenden

**Wenn das funktioniert → Test 2 bestanden! ✅**

## Troubleshooting

### Problem: "Kamera konnte nicht geöffnet werden"

**Lösung 1:** Andere Kamera-ID versuchen
```python
# In src/camera.py, Zeile 20 ändern:
self.cap = cv2.VideoCapture(1)  # Versuche Kamera 1 statt 0
```

**Lösung 2:** Prüfe ob Webcam angeschlossen ist
```bash
# Zeige verfügbare Kameras:
python -c "import cv2; print([cv2.VideoCapture(i).isOpened() for i in range(5)])"
```

### Problem: MediaPipe zu langsam / ruckartig

**Lösung:** Reduziere Auflösung
```python
# In src/main.py, Zeile 28 ändern:
camera = Camera(width=320, height=240)  # Statt 640x480
```

### Problem: Cursor zu empfindlich

**Lösung:** Erhöhe Smoothing
```python
# In src/main.py, Zeile 30 ändern:
controller = CursorController(dry_run=True, smoothing_window=10)  # Statt 5
```

### Problem: Hand wird nicht erkannt

**Lösungen:**
- ✅ Besseres Licht (Handfläche zur Kamera)
- ✅ Hand näher zur Kamera
- ✅ Hintergrund weniger komplex

### Problem: "ModuleNotFoundError: No module named 'mediapipe'"

**Lösung:** Virtual Environment nicht aktiviert
```bash
# Aktiviere venv:
venv\Scripts\activate
# Dann erneut installieren:
pip install -r requirements.txt
```

## Akzeptanzkriterien

Alle Tests bestanden wenn:

- [x] Kamera öffnet sich
- [x] Hand wird erkannt (grüne Landmarks)
- [x] Dry-Run: Console zeigt Cursor-Koordinaten
- [x] Dry-Run: Echter Cursor bewegt sich NICHT
- [x] Live-Mode: Echter Cursor bewegt sich
- [x] Bewegung ist flüssig bei 20+ FPS
- [x] Nur bei ausgestrecktem Zeigefinger Bewegung

## Nächste Schritte

Wenn alle Tests bestanden:

1. ✅ **MVP erfolgreich!** Zeigefinger steuert Maus.
2. 🎨 Settings-UI bauen (Sensitivity, Smoothing)
3. 🎯 Calibration hinzufügen
4. 👆 Click-Geste implementieren
5. 🖥️ Electron-UI für Desktop-App




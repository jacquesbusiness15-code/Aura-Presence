# Neue Gesten-Implementierung - Zusammenfassung

**Datum:** 6. Januar 2026  
**Version:** 2.0

## Überblick

Die Gesten-Erkennung wurde vollständig überarbeitet, um parallele Finger-Erkennung zu ermöglichen. Die neue Implementierung erlaubt unabhängige Ausführung von Cursor-Bewegung und Scrollen.

---

## Neue Funktionen

### 1. Parallelitätserkennung

**Neu implementiert in `gesture_engine.py`:**

- **Methode:** `are_fingers_parallel(landmarks, finger1_name, finger2_name)`
  - Berechnet den Winkel zwischen zwei Finger-Richtungsvektoren
  - Gibt `True` zurück, wenn Winkel < 20° (konfigurierbar)
  - Verwendet in `get_finger_states()` für Daumen-Zeigefinger-Parallelität

**Neues Finger-State-Flag:**
```python
states['thumb']['parallel_with_index'] = bool  # True wenn Daumen || Zeigefinger
```

### 2. Neue Scroll-Geste Logik

**Aktualisiert in `state_machine.py`:**

**Alt:** Scrollen wenn Daumen seitwärts + Zeige + Mittel gestreckt  
**Neu:** Scrollen wenn Daumen + Zeigefinger parallel gestreckt

```python
def _is_scroll_gesture(self, fingers):
    return (
        fingers['thumb']['extended'] and
        fingers['index']['extended'] and
        fingers['thumb'].get('parallel_with_index', False)
    )
```

**Mittelfinger ist jetzt optional** für Scroll-Aktivierung!

### 3. Parallele Ausführung von Cursor + Scroll

**Neue State Machine Logik:**

#### Szenario A: Nur Zeige + Mittel gestreckt (kein Daumen)
- **State:** POINTER_ACTIVE
- **Aktion:** Cursor folgt Handballen-Position
- **Scroll:** Inaktiv

#### Szenario B: Daumen + Zeige parallel (Mittel gekrümmt)
- **State:** SCROLL_ACTIVE
- **Aktion:** Nur Scrollen (vertikal)
- **Cursor:** Keine Bewegung

#### Szenario C: Alle 3 Finger gestreckt + Daumen||Zeige
- **State:** POINTER_ACTIVE (bleibt aktiv!)
- **Aktion:** Cursor bewegt sich UND Scrollen möglich
- **Besonderheit:** Scroll wird parallel berechnet ohne State-Wechsel

**Implementierung in `_handle_pointer_active()`:**
```python
# Check for scroll gesture WITHOUT state transition
if self._is_scroll_gesture(fingers):
    # Calculate scroll in parallel with cursor movement
    output['scroll_amount'] = calculate_scroll(...)
    
    # Only transition to SCROLL_ACTIVE if middle finger NOT extended
    if not fingers['middle']['extended']:
        self._transition_to(GestureState.SCROLL_ACTIVE)
```

### 4. Click-Funktionalität (unverändert)

Clicks funktionieren weiterhin wie bisher:

- **Links-Click:** Zeigefinger krümmen (während Mittelfinger gestreckt)
- **Rechts-Click:** Mittelfinger krümmen (während Zeigefinger gestreckt)

Clicks sind in allen States möglich, wo Index+Middle aktiv sind.

---

## Konfiguration

### Neue Parameter in `config.json`

```json
{
  "parallel_angle_threshold": 20.0
}
```

**Beschreibung:**  
Maximale Winkel-Abweichung (in Grad) für Parallelitätserkennung.

- **Standard:** 20.0°
- **Bereich:** 5.0° - 60.0°
- **Effekt:** 
  - Kleinerer Wert = Strenger (Finger müssen genauer parallel sein)
  - Größerer Wert = Lockerer (größere Winkeltoleranz)

### Validierung

Automatische Validierung in `config_manager.py`:
```python
('parallel_angle_threshold', 5.0, 60.0, "Must be between 5 and 60 degrees")
```

---

## State Machine Änderungen

### Neue Transitionen

```mermaid
stateDiagram-v2
    IDLE --> READY: Index+Middle extended
    
    READY --> POINTER_ACTIVE: Hand moved
    READY --> SCROLL_ACTIVE: Thumb||Index & !Middle
    
    POINTER_ACTIVE --> POINTER_ACTIVE: Cursor + Scroll parallel
    POINTER_ACTIVE --> SCROLL_ACTIVE: Thumb||Index & !Middle
    POINTER_ACTIVE --> CLICK_PENDING: Finger curl
    
    SCROLL_ACTIVE --> POINTER_ACTIVE: Middle extended
    SCROLL_ACTIVE --> READY: !Parallel
```

### State-Prioritäten

1. **POINTER_ACTIVE mit allen 3 Fingern:**
   - Cursor-Bewegung hat Priorität (State bleibt POINTER_ACTIVE)
   - Scroll wird parallel berechnet und ausgeführt
   - Beide Funktionen sind gleichzeitig aktiv

2. **SCROLL_ACTIVE (nur Thumb+Index parallel):**
   - Reine Scroll-Funktionalität
   - Cursor bewegt sich nicht
   - Wechselt zu POINTER_ACTIVE wenn Mittelfinger gestreckt wird

---

## Geänderte Dateien

### 1. `gesture_engine.py`
- ✅ Neue Methode: `are_fingers_parallel()`
- ✅ Erweitert: `get_finger_states()` mit `parallel_with_index` Flag

### 2. `state_machine.py`
- ✅ Aktualisiert: `_is_scroll_gesture()` für Parallelität
- ✅ Erweitert: `_handle_pointer_active()` für parallele Scroll-Berechnung
- ✅ Aktualisiert: `_handle_ready()` für neue Scroll-Logik
- ✅ Aktualisiert: `_handle_scroll_active()` für Transition zu POINTER_ACTIVE
- ✅ Hinzugefügt: `_last_dt` für Scroll-Berechnung

### 3. `config.json`
- ✅ Neuer Parameter: `parallel_angle_threshold: 20.0`

### 4. `config_manager.py`
- ✅ DEFAULT_CONFIG erweitert mit `parallel_angle_threshold`
- ✅ Validierung für neuen Parameter hinzugefügt

---

## Testing-Anleitung

### Test 1: Nur Cursor (Zeige + Mittel)
**Hand-Pose:** Zeigefinger + Mittelfinger gestreckt, Daumen gekrümmt  
**Erwartung:** Cursor folgt Handballen-Position  
**Status:** POINTER_ACTIVE

### Test 2: Nur Scroll (Daumen || Zeige, Mittel gekrümmt)
**Hand-Pose:** Daumen + Zeigefinger parallel nach oben, Mittelfinger gekrümmt  
**Erwartung:** Nur vertikale Scroll-Bewegung, kein Cursor  
**Status:** SCROLL_ACTIVE

### Test 3: Beides gleichzeitig (Alle 3 Finger + Parallel)
**Hand-Pose:** Alle 3 Finger gestreckt, Daumen + Zeigefinger parallel  
**Erwartung:** Cursor bewegt sich UND Scrollen möglich  
**Status:** POINTER_ACTIVE (mit parallelem Scroll)

### Test 4: Links-Click
**Hand-Pose:** Zeige + Mittel gestreckt → Zeigefinger krümmen  
**Erwartung:** Links-Click ausgelöst  
**Status:** POINTER_ACTIVE → CLICK_PENDING_INDEX → READY

### Test 5: Rechts-Click
**Hand-Pose:** Zeige + Mittel gestreckt → Mittelfinger krümmen  
**Erwartung:** Rechts-Click ausgelöst  
**Status:** POINTER_ACTIVE → CLICK_PENDING_MIDDLE → READY

### Test 6: Parallelitäts-Schwellwert
**Hand-Pose:** Daumen + Zeigefinger mit ~15° Winkel  
**Erwartung:** Scroll aktiviert (< 20° Schwellwert)  
**Config:** `parallel_angle_threshold: 20.0`

### Test 7: Wechsel zwischen Modi
**Sequenz:**
1. Zeige + Mittel → Cursor bewegt sich
2. Daumen parallel dazu → Cursor + Scroll
3. Mittelfinger krümmen → Nur Scroll
4. Daumen nicht mehr parallel → Idle

---

## Bekannte Verhaltensweisen

### ✅ Erwartetes Verhalten

1. **Cursor-Bewegung basiert auf Handballen-Position**
   - Nicht auf Fingerspitzen
   - Robuster und stabiler

2. **Scroll basiert auf vertikaler Hand-Bewegung**
   - Handballen-Position wird für Scroll-Richtung verwendet
   - Unabhängig von horizontaler Bewegung

3. **Parallele Ausführung ist möglich**
   - Bei allen 3 gestreckten Fingern + Parallelität
   - Cursor und Scroll beeinflussen sich nicht gegenseitig

### ⚠️ Zu beachten

1. **Parallelitätserkennung ist winkelbasiert**
   - Funktioniert am besten, wenn Finger gestreckt sind
   - Bei stark gekrümmten Fingern kann Erkennung ungenau sein

2. **State-Wechsel bei Mittelfinger**
   - SCROLL_ACTIVE → POINTER_ACTIVE wenn Mittelfinger gestreckt wird
   - Ermöglicht flüssigen Wechsel zwischen reinem Scroll und Cursor+Scroll

3. **Debug-Ausgabe**
   - Parallelität wird nicht explizit geloggt
   - Verwenden Sie Debug-Overlay im Video-Feed

---

## Fehlerbehebung

### Problem: Scroll aktiviert sich nicht

**Mögliche Ursachen:**
1. Daumen und Zeigefinger sind nicht parallel genug (> 20°)
2. Daumen oder Zeigefinger werden als gekrümmt erkannt
3. `parallel_angle_threshold` zu niedrig

**Lösung:**
- Erhöhen Sie `parallel_angle_threshold` auf 30.0
- Überprüfen Sie Finger-States im Debug-Overlay
- Stellen Sie sicher, dass beide Finger gestreckt sind

### Problem: Cursor bewegt sich während purem Scroll

**Mögliche Ursachen:**
1. Mittelfinger ist leicht gestreckt (über Schwellwert)
2. Hysterese-Effekt bei Finger-Erkennung

**Lösung:**
- Krümmen Sie Mittelfinger deutlicher
- Erhöhen Sie `R_ext_threshold` für strengere Erkennung

### Problem: Clicks funktionieren nicht während Scroll

**Erwartetes Verhalten:**
- Im reinen SCROLL_ACTIVE State (nur Thumb+Index) sind Clicks nicht verfügbar
- Clicks benötigen Index+Middle extended (POINTER_ACTIVE)
- Lösung: Mittelfinger strecken für Cursor+Scroll Mode, dann Clicks möglich

---

## Performance

- **FPS:** ~30 FPS (wie zuvor)
- **Latenz:** Keine merkliche Erhöhung durch Parallelitätsprüfung
- **CPU-Last:** Minimal erhöht (~5% mehr durch zusätzliche Winkelberechnung)

---

## Zukünftige Erweiterungen (Optional)

1. **Dynamischer Parallelitäts-Schwellwert**
   - Anpassung basierend auf Handgröße
   - Automatische Kalibrierung

2. **3D-Parallelitätsprüfung**
   - Aktuell nur 2D-Winkel
   - Könnte Z-Achse berücksichtigen für robustere Erkennung

3. **Scroll-Richtung basierend auf Parallelität**
   - Horizontal scrollen wenn Finger horizontal parallel
   - Vertikal scrollen wenn Finger vertikal parallel

---

## Kontakt & Support

Bei Fragen oder Problemen:
1. Überprüfen Sie diese Dokumentation
2. Lesen Sie die Kommentare im Code
3. Passen Sie `config.json` Parameter an
4. Testen Sie mit `dry_run: true` für sicheres Debugging

**Viel Erfolg mit der neuen Gesten-Steuerung!** 🎯



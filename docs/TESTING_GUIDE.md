# Sprint 1 & 2 MVP - Testing Guide

## Testing the Core Engine (Sprint 1)

### Step 1: Install Dependencies

```bash
cd python-cv
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Step 2: Run Unit Tests

```bash
pytest tests/ -v
```

**Expected Output:**
- All geometry tests pass
- All gesture engine tests pass
- All config manager tests pass

### Step 3: Test Main Application (DRY_RUN)

```bash
python src/main.py
```

**What to Test:**

1. **Hand Detection:**
   - Show hand to camera
   - Look for "IDLE → READY" transition in console
   - Check debug overlay shows finger states

2. **Cursor Movement (DRY_RUN):**
   - Extend index + middle finger
   - Move hand (NOT fingers)
   - Console should show: `[DRY-RUN] Move cursor -> (x, y)`
   - State should be "POINTER_ACTIVE"

3. **Click Detection:**
   - With index+middle extended, curl index finger
   - Console should show: `[FSM] Left click fired` after 150ms
   - Action: `[DRY-RUN] Left click`

4. **Right Click:**
   - Curl middle finger
   - Console should show: `[FSM] Right click fired`
   - Action: `[DRY-RUN] Right click`

5. **Scroll:**
   - Extend thumb + index + middle
   - Move hand UP → Console: `[DRY-RUN] Scroll DOWN`
   - Move hand DOWN → Console: `[DRY-RUN] Scroll UP`

6. **Fist Ignore:**
   - Make fist (all fingers closed)
   - State should be "IGNORED"
   - Move hand wildly → No cursor/click events

7. **Toggle DRY_RUN:**
   - Press 'D' key
   - Console: `[MouseDriver] DRY_RUN: OFF (LIVE!)`
   - **WARNING:** Now controls real cursor!
   - Press 'D' again to re-enable DRY_RUN

### Step 4: Test Configuration

```bash
# Check config.json created in python-cv/
cat config.json
```

**Verify:**
- All default values present
- dry_run: true
- sensitivity_x/y: 1500
- thresholds: R_ext=0.55, R_curl=0.40

### Step 5: Test Calibration (Standalone)

```bash
python src/calibration.py
```

**Expected:**
- Simulates 10 frames
- Calculates palm size average
- Adjusts sensitivity based on hand size

---

## Manual Integration Test Cases (TC1-TC6)

### TC1: Cursor Movement (Hand-based, NOT Finger-based)

**Setup:**
- Run `python src/main.py`
- DRY_RUN=True
- Show hand with index+middle extended

**Test A: Hand Movement**
1. Move entire hand LEFT → Cursor moves LEFT (DRY_RUN log)
2. Move entire hand RIGHT → Cursor moves RIGHT
3. Move entire hand UP → Cursor moves UP
4. Move entire hand DOWN → Cursor moves DOWN

**Expected:** ✅ Cursor follows hand movement, console shows deltas

**Test B: Finger Movement (should NOT move cursor)**
1. Keep hand stationary
2. Wiggle index finger relative to palm
3. Move fingers up/down while hand stays still

**Expected:** ✅ NO cursor movement (delta below deadzone)

**Pass Criteria:** >95% correct over 20 attempts

---

### TC2: Left Click

**Setup:**
- Index+middle extended
- Cursor stable (no hand movement)

**Test:**
1. Curl index finger
2. Hold curl for 200ms
3. Extend finger again

**Expected:**
- ✅ Console: `[FSM] POINTER_ACTIVE → CLICK_PENDING_INDEX`
- ✅ After 150ms: `[FSM] Left click fired`
- ✅ Action: `[DRY-RUN] Left click`
- ✅ NO double-click

**Pass Criteria:** Click fires once, <10% false positives

---

### TC3: Right Click

**Setup:**
- Index+middle extended

**Test:**
1. Curl middle finger
2. Hold curl for 200ms

**Expected:**
- ✅ Console: `[FSM] POINTER_ACTIVE → CLICK_PENDING_MIDDLE`
- ✅ After 150ms: `[FSM] Right click fired`
- ✅ Action: `[DRY-RUN] Right click`

**Pass Criteria:** Right-click fires correctly

---

### TC4: Scroll Down (Inverse Mapping)

**Setup:**
- Extend thumb + index + middle

**Test:**
1. Move hand UP (toward top of frame)
2. Observe console output

**Expected:**
- ✅ State: "SCROLL_ACTIVE"
- ✅ Console: `[DRY-RUN] Scroll DOWN (X clicks)`
- ✅ Scroll amount proportional to hand velocity

**Pass Criteria:** Scroll direction correct, speed proportional

---

### TC5: Scroll Up

**Setup:**
- Thumb+index+middle extended

**Test:**
1. Move hand DOWN (toward bottom of frame)

**Expected:**
- ✅ Console: `[DRY-RUN] Scroll UP (X clicks)`

---

### TC6: Fist Ignore

**Setup:**
- Make fist (all fingers closed)

**Test:**
1. Move hand wildly for 5 seconds
2. Wave fist around
3. Move up/down/left/right

**Expected:**
- ✅ State: "IGNORED"
- ✅ NO cursor movement logs
- ✅ NO click events
- ✅ NO scroll events

**Pass Criteria:** Zero false positives

---

## Success Criteria (MVP Launch)

- [ ] All unit tests pass (pytest)
- [ ] TC1-TC6 pass with >95% accuracy (10 test runs)
- [ ] Cursor follows palm_center (NOT finger tips)
- [ ] Index+Middle required for cursor movement
- [ ] Clicks debounced (150ms), <10% false positive
- [ ] Scroll inverse direction correct
- [ ] Fist suppresses all input
- [ ] DRY_RUN mode safe (no actual mouse events)
- [ ] Config persistent (JSON)
- [ ] No crashes over 10 minute session

---

## Troubleshooting

### "No hand detected"
- ✅ Check camera permissions
- ✅ Ensure good lighting
- ✅ Hand fully visible in frame

### "Cursor not moving"
- ✅ Check index+middle both extended
- ✅ Move HAND, not just fingers
- ✅ Movement > deadzone (0.03 * palm_size)

### "False click events"
- ✅ Adjust R_curl_threshold (lower = stricter)
- ✅ Increase clickDebounceMs (150 → 200ms)
- ✅ Check finger hysteresis

### "Scroll too sensitive"
- ✅ Adjust scroll_threshold (0.02 → 0.03)
- ✅ Reduce scroll_gain (1000 → 500)

---

## Next Steps After Testing

1. **If all tests pass:** Ready for Sprint 3 (Hardening)
2. **If tests fail:** Debug specific FSM transitions, adjust thresholds
3. **Performance:** Run profiling to ensure <80ms latency

---

**Report Issues:** Note failed test cases, console output, and FPS in summary




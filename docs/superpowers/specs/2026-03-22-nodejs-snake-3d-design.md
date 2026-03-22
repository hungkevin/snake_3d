# Design: Node.js 3D Snake Game

## Overview

Port the existing Python + Ursina 3D Snake game (`snake_3d_ursina.py`) to a Node.js browser-based version using Three.js. The new version runs in a single `index.html` file served by a local HTTP server.

## Goals

- Feature parity with the Python version (grid, axes, boundary, controls, camera, UI)
- Single `index.html` file with inline CSS and JS (Three.js via CDN)
- No build tools — `npm start` launches a local server and opens the browser

## Non-Goals

- Multiplayer support
- Mobile/touch controls
- Sound effects or background music
- Persistent high scores

---

## Project Structure

```
snake_3d/
├── snake_3d_ursina.py        # Existing Python version
├── README.md                  # Existing Python README
├── snake_3d_node/
│   └── index.html             # Single file: HTML + CSS + JS + Three.js (CDN)
├── package.json               # "start": "npx http-server snake_3d_node -o -c-1"
└── README_NODE.md             # Node.js version usage instructions
```

### Dependencies

- Three.js r160+ via CDN (`https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js`)
- OrbitControls via CDN (`https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js`)
- Local server: `http-server` (dev dependency)

### Startup

```bash
cd snake_3d_node && npm start
```

---

## 3D World Visualization

### 1. Dashed Grid Lines

- Three principal planes: XY (z=0), XZ (y=0), YZ (x=0)
- Each plane has dashed lines along two axes
- Color scheme (matching Python):
  - Lines along X-axis: red `rgba(255, 0, 0, 130)`
  - Lines along Y-axis: green `rgba(0, 255, 0, 130)`
  - Lines along Z-axis: blue `rgba(0, 0, 255, 130)`
- Dash: length 0.55, gap 0.35, thickness 0.03
- Line spacing: every 2 units (`range(-GRID_HALF, GRID_HALF + 1, 2)`)
- Implementation: `THREE.BoxGeometry` for each dash segment

### 2. Wireframe Boundary

- 12 edges of a cube, each represented by a thin elongated box
- Color: white semi-transparent `rgba(200, 200, 200, 0.35)`
- Edge length: `GRID_HALF * 2 + 1` = 25
- Thickness: 0.05

### 3. RGB Origin Axes Marker

- Three small axes at origin: X=red, Y=green, Z=blue
- Length: 1.2, thickness: 0.08
- Fully opaque

---

## Snake & Food

### Snake

- `Array<THREE.Mesh>` — each segment is a `BoxGeometry(0.95)` cube
- Head color: lime `#00FF00`
- Body color: `rgb(80, 220, 120)`
- Initial length: 3, positioned along -X axis, head at (0, 0, 0)
- Direction: `{x, y, z}` vector, default `(0, 1, 0)` (+Y)
- `pendingDir` mechanism: prevents 180-degree reversal, applied at each step

### Food

- Single `THREE.Mesh` with `SphereGeometry(0.6)`, red color
- Random integer position in `[-GRID_HALF, GRID_HALF]^3`
- Must not overlap with any snake segment

---

## Game Logic (Per Step)

1. Apply `pendingDir` to `dir`
2. Calculate `newHead = headPos + dir`
3. Wall collision: any coordinate outside `[-GRID_HALF, GRID_HALF]` → game over
4. Self collision: `newHead` matches any segment position → game over
5. Food check: `newHead` matches food position → ate
6. Move body: shift each segment to predecessor's position (tail to head)
7. If ate: score += 10, restore tail at previous position (snake grows), spawn new food

### Timing

- `requestAnimationFrame` provides `deltaTime`
- Accumulate `deltaTime` into `accumulator`
- When `accumulator >= speed` (seconds per step), execute one step, reset accumulator
- Identical to Python's `_accum` mechanism

---

## Controls

### Keyboard

| Key | Action | Vector |
|-----|--------|--------|
| W | Z+ | (0, 0, 1) |
| S | Z- | (0, 0, -1) |
| ↑ | Y+ | (0, 1, 0) |
| ↓ | Y- | (0, -1, 0) |
| ← | X- | (-1, 0, 0) |
| → | X+ | (1, 0, 0) |
| R | Start / Restart | - |
| F | Exit (close tab) | - |
| Space | Pause / Resume | - |
| +/= | Speed up (-0.05s) | - |
| -/_ | Slow down (+0.05s) | - |
| Z | Zoom in | - |
| X | Zoom out | - |

### Parameters

- `GRID_HALF = 12`
- `DEFAULT_SPEED = 0.5`, `MIN_SPEED = 0.05`, `MAX_SPEED = 1.5`
- `DEFAULT_CAM_DIST = 2.2`, `CAM_STEP = 0.08`

---

## Camera System

- `THREE.OrbitControls` with `enablePan = false`
- Left-click drag for rotation, scroll wheel for zoom
- Every frame: `camera.lookAt(0, 0, 0)` to keep origin centered
- Initial position: `(GRID_HALF * 1.3, GRID_HALF * 1.1, GRID_HALF * 1.6) * camDist`
- `damping = true` for smooth rotation feel
- Zoom display: show offset from `DEFAULT_CAM_DIST` (no upper/lower bound)

---

## UI (HTML Overlay)

### HUD Elements

| Position | Content | Python Equivalent |
|----------|---------|-------------------|
| Top-left | Title "3D Snake" | `txt_title` |
| Top-left below | Help text (dynamic: speed, zoom offset) | `txt_help` |
| Top-right | Score | `txt_score` |
| Center | State message | `txt_state` |

### State Messages

| State | Message | Color |
|-------|---------|-------|
| Idle | "Press R to start" | Yellow |
| Running | (empty) | - |
| Paused | "PAUSED (Space to resume)" | Yellow |
| Game Over | "GAME OVER (R to restart / F to quit)" | Red |

### State Machine

- `idle` → R → `running`
- `running` → Space → `paused`
- `paused` → Space → `running`
- `running` → collision → `gameOver`
- `gameOver` → R → reset → `running`

### CSS

- Black background (`#000`)
- `position: fixed` overlay div with `pointer-events: none`
- Monospace font for tech aesthetic
- Semi-transparent background on help text panel

---

## Rendering

### Scene Setup

- `THREE.Scene` with black background
- `THREE.PerspectiveCamera` (fov=60, near=0.1, far=500)
- `THREE.WebGLRenderer` with antialiasing, sized to window
- `AmbientLight` (soft white, intensity 0.6)
- `DirectionalLight` (white, intensity 0.8, positioned at top-right)

### Main Loop

```
function animate() {
    requestAnimationFrame(animate);
    updateGame(deltaTime);
    updateCamera();
    renderer.render(scene, camera);
}
```

### Resize Handling

- Listen to `window.resize` event
- Update `camera.aspect` and `renderer.setSize`

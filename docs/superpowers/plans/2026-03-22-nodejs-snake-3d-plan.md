# Node.js 3D Snake Game Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Port the Python + Ursina 3D Snake game to a browser-based Node.js version using Three.js, in a single `index.html` file.

**Architecture:** Single HTML file with inline CSS and JS. Three.js loaded via CDN. Game logic organized into clear sections: constants, scene setup, world building, snake/food logic, camera, controls, UI, and main loop. No build tools required.

**Tech Stack:** Three.js r160+ (CDN), OrbitControls (CDN), vanilla JS, HTML/CSS, http-server (npm)

---

## File Structure

| File | Purpose |
|------|---------|
| `snake_3d_node/index.html` | Single file: HTML structure, CSS styles, Three.js game (all inline) |
| `package.json` | npm start script using http-server |
| `README_NODE.md` | Usage instructions for the Node.js version |

---

### Task 1: Project scaffold — package.json and HTML skeleton

**Files:**
- Create: `snake_3d_node/package.json`
- Create: `snake_3d_node/index.html`

- [ ] **Step 1: Create `package.json`**

```json
{
  "name": "snake-3d-node",
  "version": "1.0.0",
  "description": "3D Snake game using Three.js",
  "scripts": {
    "start": "npx http-server snake_3d_node -o -c-1"
  },
  "devDependencies": {
    "http-server": "^14.1.1"
  }
}
```

- [ ] **Step 2: Create `index.html` skeleton with Three.js CDN**

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>3D Snake</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body { overflow: hidden; background: #000; }
    canvas { display: block; }
  </style>
</head>
<body>
  <script type="importmap">
  {
    "imports": {
      "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
      "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
    }
  }
  </script>
  <script type="module">
    import * as THREE from 'three';
    import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

    // Game code will go here
    console.log('3D Snake loaded');
  </script>
</body>
</html>
```

- [ ] **Step 3: Install dependencies and verify server starts**

```bash
cd snake_3d_node && npm install && npm start
```

- [ ] **Step 4: Commit**

```bash
git add snake_3d_node/package.json snake_3d_node/index.html
git commit -m "feat: scaffold Node.js 3D Snake project"
```

---

### Task 2: Scene, camera, renderer, and lighting

**Files:**
- Modify: `snake_3d_node/index.html` (inside `<script type="module">`)

- [ ] **Step 1: Add constants at top of script**

```javascript
const GRID_HALF = 12;
const STEP = 1;
const DEFAULT_SPEED = 0.5;
const MIN_SPEED = 0.05;
const MAX_SPEED = 1.5;
const DEFAULT_CAM_DIST = 2.2;
const CAM_STEP = 0.08;
```

- [ ] **Step 2: Set up scene, camera, renderer**

```javascript
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000000);

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 500);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(window.devicePixelRatio);
document.body.appendChild(renderer.domElement);
```

- [ ] **Step 3: Set up lighting**

```javascript
const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
scene.add(ambientLight);

const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
dirLight.position.set(GRID_HALF, GRID_HALF * 2, GRID_HALF);
scene.add(dirLight);
```

- [ ] **Step 4: Set initial camera position (matching Python)**

```javascript
function applyCamera(camDist) {
  camera.position.set(
    GRID_HALF * 1.3 * camDist,
    GRID_HALF * 1.1 * camDist,
    GRID_HALF * 1.6 * camDist
  );
  camera.lookAt(0, 0, 0);
}
applyCamera(DEFAULT_CAM_DIST);
```

- [ ] **Step 5: Handle window resize**

```javascript
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});
```

- [ ] **Step 6: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add Three.js scene, camera, lighting"
```

---

### Task 3: Visual aids — dashed grid lines

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Write helper function to create a dash segment**

```javascript
function createDash(axis, mid, fixedA, fixedB, segLen, thickness, color) {
  const geo = new THREE.BoxGeometry(
    axis === 'x' ? segLen : thickness,
    axis === 'y' ? segLen : thickness,
    axis === 'z' ? segLen : thickness
  );
  const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 130 / 255 });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(
    axis === 'x' ? mid : fixedA,
    axis === 'y' ? mid : fixedA,
    axis === 'z' ? mid : fixedB
  );
  if (axis === 'y') mesh.position.set(fixedA, mid, fixedB);
  if (axis === 'z') mesh.position.set(fixedA, fixedB, mid);
  return mesh;
}
```

- [ ] **Step 2: Write function to build dashed lines on one plane**

```javascript
function addDashedLine(axis, fixedA, fixedB, color, group) {
  const dashLen = 0.55;
  const gapLen = 0.35;
  const thickness = 0.03;
  const start = -GRID_HALF;
  const end = GRID_HALF;
  let t = start;
  while (t <= end) {
    const seg = Math.min(dashLen, end - t);
    const mid = t + seg / 2;
    const dash = createDash(axis, mid, fixedA, fixedB, seg, thickness, color);
    group.add(dash);
    t += dashLen + gapLen;
  }
}
```

- [ ] **Step 3: Build grid on all three planes**

```javascript
const gridGroup = new THREE.Group();
scene.add(gridGroup);

const colX = new THREE.Color(1, 0, 0);  // red
const colY = new THREE.Color(0, 1, 0);  // green
const colZ = new THREE.Color(0, 0, 1);  // blue

const rng = [];
for (let i = -GRID_HALF; i <= GRID_HALF; i += 2) rng.push(i);

// XY plane (z=0)
for (const y of rng) addDashedLine('x', y, 0, colX, gridGroup);
for (const x of rng) addDashedLine('y', x, 0, colY, gridGroup);

// XZ plane (y=0)
for (const z of rng) addDashedLine('x', 0, z, colX, gridGroup);
for (const x of rng) addDashedLine('z', x, 0, colZ, gridGroup);

// YZ plane (x=0)
for (const z of rng) addDashedLine('y', 0, z, colY, gridGroup);
for (const y of rng) addDashedLine('z', 0, y, colZ, gridGroup);
```

- [ ] **Step 4: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add dashed grid lines on three planes"
```

---

### Task 4: Visual aids — wireframe boundary and RGB axes

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Build wireframe cube boundary (12 edges)**

```javascript
const boundsGroup = new THREE.Group();
scene.add(boundsGroup);

const edgeLen = GRID_HALF * 2 + 1;
const thick = 0.05;
const boundColor = new THREE.Color(200 / 255, 200 / 255, 200 / 255);
const boundMat = new THREE.MeshBasicMaterial({ color: boundColor, transparent: true, opacity: 90 / 255 });

// X-direction edges (4)
for (const y of [-GRID_HALF, GRID_HALF]) {
  for (const z of [-GRID_HALF, GRID_HALF]) {
    const geo = new THREE.BoxGeometry(edgeLen, thick, thick);
    const mesh = new THREE.Mesh(geo, boundMat);
    mesh.position.set(0, y, z);
    boundsGroup.add(mesh);
  }
}

// Y-direction edges (4)
for (const x of [-GRID_HALF, GRID_HALF]) {
  for (const z of [-GRID_HALF, GRID_HALF]) {
    const geo = new THREE.BoxGeometry(thick, edgeLen, thick);
    const mesh = new THREE.Mesh(geo, boundMat);
    mesh.position.set(x, 0, z);
    boundsGroup.add(mesh);
  }
}

// Z-direction edges (4)
for (const x of [-GRID_HALF, GRID_HALF]) {
  for (const y of [-GRID_HALF, GRID_HALF]) {
    const geo = new THREE.BoxGeometry(thick, thick, edgeLen);
    const mesh = new THREE.Mesh(geo, boundMat);
    mesh.position.set(x, y, 0);
    boundsGroup.add(mesh);
  }
}
```

- [ ] **Step 2: Build RGB origin axes marker**

```javascript
const originGroup = new THREE.Group();
scene.add(originGroup);

const axLen = 1.2;
const axThick = 0.08;

// X (red)
const xGeo = new THREE.BoxGeometry(axLen, axThick, axThick);
const xMat = new THREE.MeshBasicMaterial({ color: 0xff0000 });
const xMesh = new THREE.Mesh(xGeo, xMat);
xMesh.position.set(axLen / 2, 0, 0);
originGroup.add(xMesh);

// Y (green)
const yGeo = new THREE.BoxGeometry(axThick, axLen, axThick);
const yMat = new THREE.MeshBasicMaterial({ color: 0x00ff00 });
const yMesh = new THREE.Mesh(yGeo, yMat);
yMesh.position.set(0, axLen / 2, 0);
originGroup.add(yMesh);

// Z (blue)
const zGeo = new THREE.BoxGeometry(axThick, axThick, axLen);
const zMat = new THREE.MeshBasicMaterial({ color: 0x0000ff });
const zMesh = new THREE.Mesh(zGeo, zMat);
zMesh.position.set(0, 0, axLen / 2);
originGroup.add(zMesh);
```

- [ ] **Step 3: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add wireframe boundary and RGB origin axes"
```

---

### Task 5: Snake creation and rendering

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Add game state variables**

```javascript
let snake = [];
let dir = { x: 0, y: 1, z: 0 };
let pendingDir = null;
let food = null;
let score = 0;
let speed = DEFAULT_SPEED;
let camDist = DEFAULT_CAM_DIST;
let accumulator = 0;
let gameState = 'idle'; // 'idle' | 'running' | 'paused' | 'gameOver'
```

- [ ] **Step 2: Write function to create a snake segment**

```javascript
function makeSegment(pos, idx) {
  const geo = new THREE.BoxGeometry(0.95, 0.95, 0.95);
  const color = idx === 0 ? 0x00ff00 : 0x50dc78;
  const mat = new THREE.MeshLambertMaterial({ color });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(pos.x, pos.y, pos.z);
  scene.add(mesh);
  return mesh;
}
```

- [ ] **Step 3: Write reset function (initial snake of length 3 along -X)**

```javascript
function resetGame() {
  for (const seg of snake) scene.remove(seg);
  snake = [];
  if (food) { scene.remove(food); food = null; }

  score = 0;
  accumulator = 0;
  dir = { x: 0, y: 1, z: 0 };
  pendingDir = null;
  gameState = 'idle';

  for (let i = 0; i < 3; i++) {
    snake.push(makeSegment({ x: -i * STEP, y: 0, z: 0 }, i));
  }

  spawnFood();
  updateUI();
}
```

- [ ] **Step 4: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add snake creation, reset, and rendering"
```

---

### Task 6: Food spawning

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Write spawnFood function**

```javascript
function spawnFood() {
  if (food) scene.remove(food);

  const occupied = new Set(snake.map(s => `${s.position.x},${s.position.y},${s.position.z}`));
  let fx, fy, fz;
  do {
    fx = Math.floor(Math.random() * (GRID_HALF * 2 + 1)) - GRID_HALF;
    fy = Math.floor(Math.random() * (GRID_HALF * 2 + 1)) - GRID_HALF;
    fz = Math.floor(Math.random() * (GRID_HALF * 2 + 1)) - GRID_HALF;
  } while (occupied.has(`${fx},${fy},${fz}`));

  const geo = new THREE.SphereGeometry(0.6, 16, 16);
  const mat = new THREE.MeshLambertMaterial({ color: 0xff0000 });
  food = new THREE.Mesh(geo, mat);
  food.position.set(fx, fy, fz);
  scene.add(food);
}
```

- [ ] **Step 2: Integrate into resetGame (already calls spawnFood in Task 5)**

No additional code needed — already wired in Task 5, Step 3.

- [ ] **Step 3: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add food spawning with collision avoidance"
```

---

### Task 7: Game step logic — movement and collision

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Write bounds check**

```javascript
function inBounds(p) {
  return (
    p.x >= -GRID_HALF && p.x <= GRID_HALF &&
    p.y >= -GRID_HALF && p.y <= GRID_HALF &&
    p.z >= -GRID_HALF && p.z <= GRID_HALF
  );
}
```

- [ ] **Step 2: Write game step function**

```javascript
function gameStep() {
  if (pendingDir) {
    dir = { ...pendingDir };
    pendingDir = null;
  }

  const head = snake[0].position;
  const newHead = {
    x: head.x + dir.x * STEP,
    y: head.y + dir.y * STEP,
    z: head.z + dir.z * STEP
  };

  // Wall collision
  if (!inBounds(newHead)) {
    gameState = 'gameOver';
    updateUI();
    return;
  }

  // Self collision
  for (const seg of snake) {
    if (seg.position.x === newHead.x && seg.position.y === newHead.y && seg.position.z === newHead.z) {
      gameState = 'gameOver';
      updateUI();
      return;
    }
  }

  const ate = food && newHead.x === food.position.x && newHead.y === food.position.y && newHead.z === food.position.z;

  // Save tail position before moving
  const tailPrev = {
    x: snake[snake.length - 1].position.x,
    y: snake[snake.length - 1].position.y,
    z: snake[snake.length - 1].position.z
  };

  // Move body (tail to head)
  for (let i = snake.length - 1; i > 0; i--) {
    snake[i].position.copy(snake[i - 1].position);
  }
  snake[0].position.set(newHead.x, newHead.y, newHead.z);

  if (ate) {
    score += 10;
    const newSeg = makeSegment(tailPrev, snake.length);
    snake.push(newSeg);
    spawnFood();
    updateUI();
  }
}
```

- [ ] **Step 3: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add game step logic with movement and collision"
```

---

### Task 8: Keyboard controls

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Write direction request function (180-degree prevention)**

```javascript
function requestDir(newDir) {
  if (newDir.x === -dir.x && newDir.y === -dir.y && newDir.z === -dir.z) return;
  pendingDir = newDir;
}
```

- [ ] **Step 2: Add keydown event listener**

```javascript
document.addEventListener('keydown', (e) => {
  const key = e.key.toLowerCase();

  // Start / restart
  if (key === 'r') {
    if (gameState === 'gameOver') resetGame();
    gameState = 'running';
    accumulator = 0;
    updateUI();
    return;
  }

  // Quit
  if (key === 'f') {
    window.close();
    return;
  }

  // Speed
  if (key === '+' || key === '=') {
    speed = Math.max(MIN_SPEED, speed - 0.05);
    updateUI();
    return;
  }
  if (key === '-' || key === '_') {
    speed = Math.min(MAX_SPEED, speed + 0.05);
    updateUI();
    return;
  }

  // Pause
  if (key === ' ') {
    e.preventDefault();
    if (gameState === 'running') { gameState = 'paused'; updateUI(); }
    else if (gameState === 'paused') { gameState = 'running'; updateUI(); }
    return;
  }

  // Zoom
  if (key === 'z') {
    camDist -= CAM_STEP;
    applyCamera(camDist);
    updateUI();
    return;
  }
  if (key === 'x') {
    camDist += CAM_STEP;
    applyCamera(camDist);
    updateUI();
    return;
  }

  // Direction
  if (gameState !== 'running') return;
  if (key === 'w') requestDir({ x: 0, y: 0, z: 1 });
  else if (key === 's') requestDir({ x: 0, y: 0, z: -1 });
  else if (key === 'arrowup') requestDir({ x: 0, y: 1, z: 0 });
  else if (key === 'arrowdown') requestDir({ x: 0, y: -1, z: 0 });
  else if (key === 'arrowleft') requestDir({ x: -1, y: 0, z: 0 });
  else if (key === 'arrowright') requestDir({ x: 1, y: 0, z: 0 });
});
```

- [ ] **Step 3: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add all keyboard controls"
```

---

### Task 9: Camera controls (OrbitControls)

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Set up OrbitControls with pan disabled**

```javascript
const controls = new OrbitControls(camera, renderer.domElement);
controls.enablePan = false;
controls.enableDamping = true;
controls.dampingFactor = 0.1;
controls.target.set(0, 0, 0);
```

- [ ] **Step 2: Ensure lookAt(0,0,0) every frame in animate loop**

Already handled — OrbitControls updates camera target. We also call `camera.lookAt(0, 0, 0)` after controls update in the animate loop.

- [ ] **Step 3: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add OrbitControls with pan disabled"
```

---

### Task 10: UI overlay (HUD)

**Files:**
- Modify: `snake_3d_node/index.html` (both `<style>` and `<script>`)

- [ ] **Step 1: Add HTML overlay elements**

Add inside `<body>`, before the script tag:

```html
<div id="hud">
  <div id="hud-left">
    <div id="title">3D Snake</div>
    <div id="help"></div>
  </div>
  <div id="hud-right">
    <div id="score">Score: 0</div>
  </div>
  <div id="state-msg"></div>
</div>
```

- [ ] **Step 2: Add CSS for HUD**

```css
#hud {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  pointer-events: none;
  font-family: 'Courier New', monospace;
  color: white;
}
#hud-left {
  position: absolute;
  top: 15px; left: 20px;
}
#title {
  font-size: 24px;
  margin-bottom: 8px;
}
#help {
  font-size: 14px;
  color: #00bfff;
  background: rgba(0,0,0,0.5);
  padding: 6px 10px;
  border-radius: 4px;
  white-space: pre-line;
  line-height: 1.5;
}
#hud-right {
  position: absolute;
  top: 15px; right: 20px;
}
#score {
  font-size: 24px;
}
#state-msg {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 36px;
  text-align: center;
}
```

- [ ] **Step 3: Write updateUI function**

```javascript
function updateUI() {
  document.getElementById('score').textContent = `Score: ${score}`;
  document.getElementById('help').textContent =
    `R: Start  |  F: Quit\n` +
    `W/S: Z+/Z-\n` +
    `Arrow keys: Fwd/Back/Left/Right (Y+/Y-/X-/X+)\n` +
    `+/-: Speed  (Now: ${speed.toFixed(2)}s/step)\n` +
    `Z/X: Zoom in/out (Offset: ${(camDist - DEFAULT_CAM_DIST >= 0 ? '+' : '') + (camDist - DEFAULT_CAM_DIST).toFixed(2)})  |  Space: Pause`;

  const stateEl = document.getElementById('state-msg');
  if (gameState === 'gameOver') {
    stateEl.textContent = 'GAME OVER (R to restart / F to quit)';
    stateEl.style.color = 'red';
  } else if (gameState === 'paused') {
    stateEl.textContent = 'PAUSED (Space to resume)';
    stateEl.style.color = 'yellow';
  } else if (gameState === 'running') {
    stateEl.textContent = '';
  } else {
    stateEl.textContent = 'Press R to start';
    stateEl.style.color = 'yellow';
  }
}
```

- [ ] **Step 4: Call resetGame and updateUI at startup**

```javascript
resetGame();
```

- [ ] **Step 5: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add HUD overlay with score, help text, and state messages"
```

---

### Task 11: Main game loop

**Files:**
- Modify: `snake_3d_node/index.html`

- [ ] **Step 1: Write animate loop with delta time accumulation**

```javascript
let lastTime = performance.now();

function animate() {
  requestAnimationFrame(animate);

  const now = performance.now();
  const dt = (now - lastTime) / 1000;
  lastTime = now;

  // Game step timing
  if (gameState === 'running') {
    accumulator += dt;
    if (accumulator >= speed) {
      accumulator = 0;
      gameStep();
    }
  }

  // Update camera controls
  controls.update();

  // Ensure origin stays centered
  camera.lookAt(0, 0, 0);

  renderer.render(scene, camera);
}

animate();
```

- [ ] **Step 2: Verify complete game works**

Open browser at `http://localhost:8080`, test:
- Press R to start
- Use W/S, arrow keys to move
- Eat food, score increases
- Hit wall or self → Game Over
- Space to pause/resume
- +/- to change speed, Z/X to zoom
- Drag mouse to rotate camera
- Scroll to zoom camera

- [ ] **Step 3: Commit**

```bash
git add snake_3d_node/index.html
git commit -m "feat: add main game loop with delta time"
```

---

### Task 12: README and documentation

**Files:**
- Create: `README_NODE.md`

- [ ] **Step 1: Write README_NODE.md**

```markdown
# 3D Snake（Node.js + Three.js 版本）

這是一個使用 **Node.js + Three.js** 的瀏覽器版 3D 貪吃蛇遊戲，完整移植自 Python + Ursina 版本。

## 安裝與執行

```bash
npm install
npm start
```

會自動開啟瀏覽器到 `http://localhost:8080`。

## 操作方式

### 開始 / 退出 / 暫停

| 按鍵 | 功能 |
|------|------|
| R | 開始 / 重新開始 |
| F | 退出（關閉頁面） |
| Space | 暫停 / 繼續 |

### 滑鼠（旋轉 / 縮放）

- **左鍵拖曳**：旋轉視角
- **滾輪**：縮放視角

### 移動

| 按鍵 | 方向 |
|------|------|
| W | Z+ |
| S | Z- |
| ↑ | Y+ |
| ↓ | Y- |
| ← | X- |
| → | X+ |

### 速度 / 縮放

| 按鍵 | 功能 |
|------|------|
| +/= | 加速 |
| -/_ | 減速 |
| Z | Zoom in |
| X | Zoom out |

## 遊戲規則

1. 吃到紅色食物得分 +10，蛇長 +1
2. 撞到邊界 Game Over
3. 撞到自己 Game Over
```

- [ ] **Step 2: Commit**

```bash
git add README_NODE.md
git commit -m "docs: add Node.js version README"
```

---

## Summary

| Task | Description | Estimated Steps |
|------|-------------|----------------|
| 1 | Project scaffold | 4 steps |
| 2 | Scene, camera, lighting | 6 steps |
| 3 | Dashed grid lines | 4 steps |
| 4 | Boundary + axes | 3 steps |
| 5 | Snake creation | 4 steps |
| 6 | Food spawning | 3 steps |
| 7 | Game step logic | 3 steps |
| 8 | Keyboard controls | 3 steps |
| 9 | Camera controls | 3 steps |
| 10 | UI overlay | 5 steps |
| 11 | Main game loop | 3 steps |
| 12 | README | 2 steps |

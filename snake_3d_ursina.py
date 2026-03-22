"""snake_3d_ursina_fixed.py

3D Snake (Ursina)

Controls:
- W/S: Up/Down (Y+/Y-)
- Arrow keys: Forward/Back/Left/Right (Z+/Z-/X-/X+)
- R: Start (or restart after game over)
- F: Quit
- +/-: Speed (default 0.50s per step)
"""

from __future__ import annotations

from ursina import (
    Ursina,
    Entity,
    Text,
    Vec3,
    color,
    held_keys,
    time,
    destroy,
    camera,
    application,
    EditorCamera,
    mouse,
)
import random


# ===== 可調參數 =====
GRID_HALF = 12          # 立方體空間半徑；座標範圍 [-GRID_HALF, GRID_HALF]
STEP = 1                # 每次移動 1 格
DEFAULT_SPEED = 0.5     # 秒/步
MIN_SPEED = 0.05
MAX_SPEED = 1.5

# 相機縮放
# 需求：以 2.2 當作預設大小，並把 2.2 視為「0」(基準)
# 另外：zoom 不要限制（允許 <0 / >0 的 offset）
DEFAULT_CAM_DIST = 2.2
CAM_STEP = 0.08


class Game:
    def __init__(self):
        self.speed = DEFAULT_SPEED
        self.running = False
        self.game_over = False

        self.paused = False

        self.cam_dist = DEFAULT_CAM_DIST
        self._apply_camera()

        # 鎖定「螢幕中心=世界原點投影」：每幀強制相機看向 (0,0,0)
        self.lock_center = True

        # 方向鍵對應（依使用者需求）：
        # - W/S : Z+/Z-
        # - Fwd/Back (↑/↓): Y+/Y-
        # - Left/Right (←/→): X-/X+
        self.snake: list[Entity] = []
        self.dir = Vec3(0, 1, 0)  # +Y (forward)
        self.pending_dir: Vec3 | None = None
        self.food: Entity | None = None
        self.score = 0
        self._accum = 0.0

        self._build_world()
        self.reset_entities()

    # ===== 世界/視覺 =====
    def _build_world(self):
        # 取消白色/灰色平面：不建立地面

        # 格線（虛線）：在三個主平面上畫線
        self._grid: list[Entity] = []
        self._build_grid()

        # 外框（線框感）
        self._bounds: list[Entity] = []
        edge_len = GRID_HALF * 2 + 1
        thickness = 0.05
        c = color.rgba(200, 200, 200, 90)

        # 12 條邊：用細長 cube 表示
        # x 方向邊（4 條）
        for y in (-GRID_HALF, GRID_HALF):
            for z in (-GRID_HALF, GRID_HALF):
                self._bounds.append(Entity(model='cube', color=c, scale=(edge_len, thickness, thickness), position=Vec3(0, y, z)))

        # y 方向邊（4 條）
        for x in (-GRID_HALF, GRID_HALF):
            for z in (-GRID_HALF, GRID_HALF):
                self._bounds.append(Entity(model='cube', color=c, scale=(thickness, edge_len, thickness), position=Vec3(x, 0, z)))

        # z 方向邊（4 條）
        for x in (-GRID_HALF, GRID_HALF):
            for y in (-GRID_HALF, GRID_HALF):
                self._bounds.append(Entity(model='cube', color=c, scale=(thickness, thickness, edge_len), position=Vec3(x, y, 0)))

        # 相機外視角（初始由 _apply_camera 控制）
        self._apply_camera()

        # 座標原點標示（RGB 軸向小十字）
        self._origin: list[Entity] = []
        self._build_origin_marker()

    def _build_origin_marker(self):
        thickness = 0.08
        length = 1.2
        alpha = 255
        # X (red)
        self._origin.append(Entity(model='cube', color=color.rgba(255, 0, 0, alpha), scale=(length, thickness, thickness), position=Vec3(length / 2, 0, 0)))
        # Y (green)
        self._origin.append(Entity(model='cube', color=color.rgba(0, 255, 0, alpha), scale=(thickness, length, thickness), position=Vec3(0, length / 2, 0)))
        # Z (blue)
        self._origin.append(Entity(model='cube', color=color.rgba(0, 0, 255, alpha), scale=(thickness, thickness, length), position=Vec3(0, 0, length / 2)))

    def _build_grid(self):
        # 用一段段短線做「虛線」效果
        dash_len = 0.55
        gap_len = 0.35
        thickness = 0.03

        def add_dashed_line(axis: str, fixed_a: float, fixed_b: float, col):
            """Create dashed line along one axis.

            axis: 'x'|'y'|'z' is the direction the line goes.
            fixed_a/fixed_b: the other two coordinates.
            """
            start = -GRID_HALF
            end = GRID_HALF
            t = start
            while t <= end:
                seg = min(dash_len, end - t)
                mid = t + seg / 2
                if axis == 'x':
                    pos = Vec3(mid, fixed_a, fixed_b)
                    scale = (seg, thickness, thickness)
                elif axis == 'y':
                    pos = Vec3(fixed_a, mid, fixed_b)
                    scale = (thickness, seg, thickness)
                else:  # 'z'
                    pos = Vec3(fixed_a, fixed_b, mid)
                    scale = (thickness, thickness, seg)
                self._grid.append(Entity(model='cube', color=col, scale=scale, position=pos))
                t += dash_len + gap_len

        # 顏色規則：
        # - X 軸向的線（沿 X 延伸）用 Red
        # - Y 軸向的線（沿 Y 延伸）用 Green
        # - Z 軸向的線（沿 Z 延伸）用 Blue
        col_x = color.rgba(255, 0, 0, 130)
        col_y = color.rgba(0, 255, 0, 130)
        col_z = color.rgba(0, 0, 255, 130)

        rng = range(-GRID_HALF, GRID_HALF + 1, 2)

        # XY 平面（z=0）：畫 X 向線與 Y 向線
        for y in rng:
            add_dashed_line('x', y, 0, col_x)
        for x in rng:
            add_dashed_line('y', x, 0, col_y)

        # XZ 平面（y=0）：畫 X 向線與 Z 向線
        for z in rng:
            add_dashed_line('x', 0, z, col_x)
        for x in rng:
            add_dashed_line('z', x, 0, col_z)

        # YZ 平面（x=0）：畫 Y 向線與 Z 向線
        for z in rng:
            add_dashed_line('y', 0, z, col_y)
        for y in rng:
            add_dashed_line('z', 0, y, col_z)

    def _apply_camera(self):
        # 以固定方向向量做 zoom（改變距離，不改變視角方向）
        camera.position = Vec3(GRID_HALF * 1.3, GRID_HALF * 1.1, GRID_HALF * 1.6) * self.cam_dist
        camera.look_at(Vec3(0, 0, 0))

    def _ui(self):
        # 文字 UI
        self.txt_title = Text(text='3D Snake (Ursina)', position=(-0.86, 0.47), scale=1.2, color=color.white)
        self.txt_head = Text(text='Head: (0, 0, 0)', position=(-0.86, 0.40), scale=1.0, color=color.yellow)
        self.txt_food = Text(text='Food: (0, 0, 0)', position=(-0.86, 0.33), scale=1.0, color=color.red)
        self.txt_help = Text(
            text=(
                'R: Start  |  F: Quit\n'
                'W/S: Z+/Z-\n'
                'Arrow keys: Fwd/Back/Left/Right (Y+/Y-/X-/X+)\n'
                '+/-: Speed  (Now: 0.50s/step)\n'
                'Z/X: Zoom in/out  |  Space: Pause'
            ),
            position=(-0.86, 0.25),
            scale=1.0,
            color=color.azure,
        )
        self.txt_score = Text(text='Score: 0', position=(0.62, 0.47), scale=1.2, color=color.white)
        self.txt_state = Text(text='Press R to start', position=(-0.1, 0.0), scale=1.8, color=color.yellow)

    # ===== 遊戲狀態 =====
    def reset_entities(self):
        # 清掉舊的
        for seg in self.snake:
            destroy(seg)
        self.snake.clear()
        if self.food is not None:
            destroy(self.food)
            self.food = None

        self.score = 0
        self.game_over = False
        self.running = False
        self._accum = 0.0

        # 初始蛇長 3（沿 -X 排列，頭在最前）
        head = Vec3(0, 0, 0)
        self.dir = Vec3(0, 1, 0)
        self.pending_dir = None
        for i in range(3):
            pos = head + Vec3(-i * STEP, 0, 0)
            self.snake.append(self._make_seg(pos, i))

        self._spawn_food()
        self._sync_ui()

    def _make_seg(self, pos: Vec3, idx: int) -> Entity:
        # 頭部較亮
        base = color.yellow if idx == 0 else color.gray
        return Entity(model='cube', position=pos, scale=0.95, color=base)

    def _spawn_food(self):
        occupied = {tuple(seg.position) for seg in self.snake}
        while True:
            x = random.randint(-GRID_HALF, GRID_HALF)
            y = random.randint(-GRID_HALF, GRID_HALF)
            z = random.randint(-GRID_HALF, GRID_HALF)
            if (x, y, z) not in occupied:
                break
        self.food = Entity(model='sphere', scale=0.6, color=color.red, position=Vec3(x, y, z))

    def _sync_ui(self):
        # UI 可能尚未建立
        if not hasattr(self, 'txt_score'):
            return
        self.txt_score.text = f'Score: {self.score}'
        if self.snake:
            h = self.snake[0].position
            self.txt_head.text = f'Head: ({h.x}, {h.y}, {h.z})'
        if self.food:
            f = self.food.position
            self.txt_food.text = f'Food: ({f.x}, {f.y}, {f.z})'
        self.txt_help.text = (
            'R: Start  |  F: Quit\n'
            'W/S: Z+/Z-\n'
            'Arrow keys: Fwd/Back/Left/Right (Y+/Y-/X-/X+)\n'
            f'+/-: Speed  (Now: {self.speed:.2f}s/step)\n'
            f'Z/X: Zoom in/out (Offset: {self.cam_dist - DEFAULT_CAM_DIST:+.2f})  |  Space: Pause'
        )
        if self.game_over:
            self.txt_state.text = 'GAME OVER (R to restart / F to quit)'
            self.txt_state.color = color.red
        elif self.paused:
            self.txt_state.text = 'PAUSED (Space to resume)'
            self.txt_state.color = color.yellow
        elif self.running:
            self.txt_state.text = ''
        else:
            self.txt_state.text = 'Press R to start'
            self.txt_state.color = color.yellow

    def toggle_pause(self):
        if self.game_over:
            return
        if not self.running:
            return
        self.paused = not self.paused
        self._sync_ui()

    def zoom(self, delta: float):
        self.cam_dist = self.cam_dist + delta
        self._apply_camera()
        self._sync_ui()

    # ===== 控制 =====
    def request_dir(self, new_dir: Vec3):
        # 防止 180 度反向
        if new_dir == -self.dir:
            return
        self.pending_dir = new_dir

    def set_speed(self, new_speed: float):
        self.speed = max(MIN_SPEED, min(MAX_SPEED, new_speed))
        self._sync_ui()

    # ===== 遊戲邏輯 =====
    def _in_bounds(self, p: Vec3) -> bool:
        return (
            -GRID_HALF <= p.x <= GRID_HALF and
            -GRID_HALF <= p.y <= GRID_HALF and
            -GRID_HALF <= p.z <= GRID_HALF
        )

    def _step(self):
        if self.pending_dir is not None:
            self.dir = self.pending_dir
            self.pending_dir = None

        head_pos = self.snake[0].position
        new_head = head_pos + self.dir * STEP

        # 撞牆
        if not self._in_bounds(new_head):
            self.game_over = True
            self.running = False
            self._sync_ui()
            return

        # 撞自己
        for seg in self.snake:
            if new_head == seg.position:
                self.game_over = True
                self.running = False
                self._sync_ui()
                return

        ate = (self.food is not None and new_head == self.food.position)

        # 身體往後挪（從尾到頭）
        tail_prev = self.snake[-1].position
        for i in range(len(self.snake) - 1, 0, -1):
            self.snake[i].position = self.snake[i - 1].position
        self.snake[0].position = new_head

        if ate:
            self.score += 10
            # 長一節：把尾巴上一格補回去
            self.snake.append(self._make_seg(tail_prev, len(self.snake)))
            if self.food is not None:
                destroy(self.food)
                self.food = None
            self._spawn_food()
        self._sync_ui()

    def update(self):
        if self.lock_center:
            camera.look_at(Vec3(0, 0, 0))

        # 未開始/已結束
        if not self.running or self.game_over:
            return

        if self.paused:
            return

        # 連續按鍵（held_keys）也能調整方向
        # 需求：W/S : Z+/Z- ; ↑/↓ : Y+/Y- ; ←/→ : X-/X+
        if held_keys['w']:
            self.request_dir(Vec3(0, 0, 1))
        elif held_keys['s']:
            self.request_dir(Vec3(0, 0, -1))
        elif held_keys['up arrow']:
            self.request_dir(Vec3(0, 1, 0))
        elif held_keys['down arrow']:
            self.request_dir(Vec3(0, -1, 0))
        elif held_keys['left arrow']:
            self.request_dir(Vec3(-1, 0, 0))
        elif held_keys['right arrow']:
            self.request_dir(Vec3(1, 0, 0))

        self._accum += time.dt
        if self._accum >= self.speed:
            # 若 dt 太大，仍只走一步（避免卡頓時狂跳）
            self._accum = 0.0
            self._step()


app = Ursina()

# 先建立 EditorCamera，再建立 Game（避免 Game 設相機後被 EditorCamera 覆蓋）
# 滑鼠拖曳旋轉/縮放視角（EditorCamera）
# 需求：取消平移功能，整體框架保持在螢幕中心
editor_camera = EditorCamera(rotation_smoothing=2, panning_smoothing=0)
editor_camera.pan_speed = 0
editor_camera.panning = False
editor_camera.rotation_speed = 0  # 由下方自訂邏輯接管：僅允許「左鍵拖曳」旋轉
try:
    editor_camera.target = Vec3(0, 0, 0)
except Exception:
    pass
try:
    editor_camera.target = Vec3(0, 0, 0)
except Exception:
    # 部分版本沒有 target 屬性，忽略
    pass

game = Game()
game._ui()

# 強制把初始視角拉回原點中心
game._apply_camera()
camera.look_at(Vec3(0, 0, 0))


def _apply_left_mouse_orbit(dt: float):
    """Only allow orbit/rotation when holding LEFT mouse button.

    Ursina/EditorCamera 預設的滑鼠旋轉行為在不同版本可能綁定不同按鍵。
    這裡改成明確規則：只有按住左鍵拖曳才旋轉。
    """
    if not mouse.left:
        return
    # 滑鼠移動量（以畫面比例為單位），累加到 EditorCamera 的旋轉
    d = mouse.velocity
    if d.x == 0 and d.y == 0:
        return

    # 速度係數：可視需要微調
    sens = 220
    editor_camera.rotation_y += d.x * sens
    editor_camera.rotation_x -= d.y * sens


def input(key):
    # Ursina 有時會傳入像 'w'、'W' 或 'space'、'up arrow' 之類的字串。
    # 這裡統一轉小寫，確保按鍵不分大小寫。
    if isinstance(key, str):
        key = key.lower()

    # 開始/結束
    if key == 'r':
        if game.game_over:
            game.reset_entities()
        game.running = True
        game.paused = False
        game._sync_ui()
        return

    if key == 'f':
        application.quit()
        return

    # 調速
    if key in ('+', '='):
        game.set_speed(game.speed - 0.05)
        return
    if key in ('-', '_'):
        game.set_speed(game.speed + 0.05)
        return

    # 暫停
    if key == 'space':
        game.toggle_pause()
        return

    # zoom
    if key == 'z':
        game.zoom(-CAM_STEP)
        return
    if key == 'x':
        game.zoom(+CAM_STEP)
        ret

    # 方向（離散按鍵）
    # 需求：W/S : Z+/Z- ; ↑/↓ : Y+/Y- ; ←/→ : X-/X+
    if key == 'w':
        game.request_dir(Vec3(0, 0, 1))
    elif key == 's':
        game.request_dir(Vec3(0, 0, -1))
    elif key == 'up arrow':
        game.request_dir(Vec3(0, 1, 0))
    elif key == 'down arrow':
        game.request_dir(Vec3(0, -1, 0))
    elif key == 'left arrow':
        game.request_dir(Vec3(-1, 0, 0))
    elif key == 'right arrow':
        game.request_dir(Vec3(1, 0, 0))


def update():
    game.update()
    _apply_left_mouse_orbit(time.dt)


app.run()

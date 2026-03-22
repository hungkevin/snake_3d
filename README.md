# 3D Snake（Ursina 版本）

這是一個使用 **Python + Ursina** 的 3D 貪吃蛇遊戲。

> 本專案同時包含其他版本（例如 `snake_3d.py` / `snake_3d_ursina.py`），本 README 以 `snake_3d_ursina.py` 的實際行為為準。

## 功能特點（`snake_3d_ursina.py`）

- 🎮 **3D 立方體空間**：座標範圍為 `[-GRID_HALF, GRID_HALF]`（預設 `GRID_HALF = 12`）
- 🧭 **視覺輔助**：三個主平面虛線格線 + 立方體外框 + 原點 RGB 軸向標示
- 🎥 **固定看向原點**：相機每幀 `look_at(0,0,0)`，確保畫面中心維持在世界原點
- ⏯️ **暫停/繼續**：遊戲中可暫停
- ⚡ **可調整速度**：即時用按鍵調整每步間隔（秒/步）
- 🔎 **縮放（不設上限/下限）**：以 `DEFAULT_CAM_DIST = 2.2` 為基準，顯示 offset

## 安裝依賴

此版本需要 Ursina：

```bash
uv pip install ursina
```

（如果你使用的是一般 pip：`pip install ursina`）

## 執行

```bash
python snake_3d_ursina.py
```

## 操作方式

### 開始 / 退出 / 暫停

| 按鍵 | 功能 |
|---|---|
| R | 開始 / 重新開始（Game Over 後） |
| F | 退出 |
| Space | 暫停 / 繼續（僅在遊戲進行中有效） |

### 滑鼠（旋轉 / 縮放）

此版本有啟用 `EditorCamera`：

- **滑鼠拖曳**：旋轉視角
- **滑鼠滾輪**：縮放視角

另外程式也會每幀讓相機 `look_at(0,0,0)`，並關閉平移（panning），用來確保世界原點維持在畫面中心。

### 移動（依 `snake_3d_ursina.py` 的映射）

> 注意：此版本把 **W/S** 對應到 **Z 軸**，而方向鍵對應到 **Y/X 軸**。

| 按鍵 | 方向 | 向量 |
|---|---|---|
| W | Z+ | `(0, 0, 1)` |
| S | Z- | `(0, 0, -1)` |
| ↑ | Y+ | `(0, 1, 0)` |
| ↓ | Y- | `(0, -1, 0)` |
| ← | X- | `(-1, 0, 0)` |
| → | X+ | `(1, 0, 0)` |

規則：不允許 180 度直接反向（例如當前往 +X 走時，不能立刻改成 -X）。

### 速度（秒/步）

| 按鍵 | 功能 |
|---|---|
| + / = | 加快（每次 -0.05s） |
| - / _ | 變慢（每次 +0.05s） |

速度限制：`MIN_SPEED = 0.05`、`MAX_SPEED = 1.5`，預設 `DEFAULT_SPEED = 0.5`。

### Zoom（相機距離）

| 按鍵 | 功能 |
|---|---|
| Z | Zoom in（距離 -0.08） |
| X | Zoom out（距離 +0.08） |

UI 會顯示相對於基準 `DEFAULT_CAM_DIST = 2.2` 的 offset（可正可負，不限制範圍）。

## 遊戲規則

1. 吃到紅色球體食物（`sphere`）得分 +10，並且蛇長 +1
2. 撞到邊界（超出 `[-GRID_HALF, GRID_HALF]`）Game Over
3. 撞到自己 Game Over

## 可調參數

在 `snake_3d_ursina.py` 檔案頂部可調整：

- `GRID_HALF`：空間半徑（越大可活動範圍越大）
- `DEFAULT_SPEED` / `MIN_SPEED` / `MAX_SPEED`
- `DEFAULT_CAM_DIST` / `CAM_STEP`
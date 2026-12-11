# 🎯 Fundamentos da Programação — Final Project

A game collection built in **Python** with **graphics.py**: a main menu plus several independent scenarios.

What matters most is the design, more than the games themselves:

> 🧩 **Object-oriented**: every thing on screen is an object that owns its own drawing and behaviour.
> ⚙️ **Config-driven**: every number, colour, position and map lives in one JSON file. The code has **no magic numbers**.

---

## 📑 Table of Contents
- [🚀 How to Run](#-how-to-run)
- [🎮 Scenarios](#-scenarios)
- [🏗️ Architecture](#️-architecture)
- [⚙️ Config-Driven Design](#️-config-driven-design)
- [🧩 Object-Oriented Design](#-object-oriented-design)
- [📁 Project Structure](#-project-structure)
- [➕ Adding a New Scenario](#-adding-a-new-scenario)
- [📝 Notes](#-notes)

---

## 🚀 How to Run

```bash
# Fedora: graphics.py needs Tkinter
sudo dnf install python3-tkinter

# run from the project root
python3 main.py
```

🖱️ Choose a scenario → 🔴 **START** → ❌ **QUIT** to go back.

---

## 🎮 Scenarios

| # | Scenario | Idea | Controls |
|---|----------|------|----------|
| 🏠 | **Main Menu** | Choose a scenario | Click a number → **START** |
| 1️⃣ | **Shooting Range** | Hit targets that move to random spots | ⬆️⬇️ angle · ⬅️➡️ power · `Space` shoot |
| 2️⃣ | **Trajectories** | A drone follows a path (ring, eight, heart or a loaded CSV) | Click a path button |
| 3️⃣ | 🚧 *In development* | — | — |
| 4️⃣ | **Physics Puzzle** | Draw a solid shape so the ball bounces into the enemies behind a wall | Click points → **Pronto** · aim and shoot |

---

## 🏗️ Architecture

### 🔄 Data flow

Data only moves **one way**: from the JSON file to objects drawn on screen.

```mermaid
flowchart LR
    JSON["config.json<br/>all the data"] --> LOADER["loader.py<br/>load_scenario()"]
    LOADER --> TYPES["types_config.py<br/>Scenario + Settings<br/>frozen dataclasses"]
    TYPES --> SCENE["scenarios/scenario_X.py<br/>run_scenario_X()"]
    SCENE --> CLASSES["classes.py<br/>Button, Target, Ball,<br/>Character, PhysicalBody"]
    TYPES -. settings passed in .-> CLASSES
```

### 🧱 Layers

| Layer | File | Responsibility | Never does |
|-------|------|----------------|------------|
| 📄 Data | `config/config.json` | Holds every value | Contain logic |
| 📥 Loader | `config/loader.py` | JSON → `Scenario` object | Create graphics |
| 🧩 Types | `config/types_config.py` | Describe things as immutable data | Hold game state |
| 🎨 Objects | `graphical_logic/classes.py` | Draw things and give them behaviour | Read the config |
| 📐 Math | `graphical_logic/trajectory_math.py` | Pure math for paths | Draw anything |
| 🎬 Scenarios | `scenarios/*.py` | Build objects and run the game loop | Depend on other scenarios |
| 🎛️ Orchestrator | `orchestrator/orchestrator.py` | Look up and start the right scenario | Know how a scenario works |

### ▶️ What happens when you start a scenario

```mermaid
sequenceDiagram
    participant Main as main.py
    participant Orch as Orchestrator
    participant Menu as main_menu
    participant Scene as run_scenario_X
    participant Loader as loader

    Main->>Orch: create with a dict of scenario id -> function
    Main->>Orch: start_orchestrator()
    Orch->>Menu: run_scenario_main_menu(callback)
    Menu->>Menu: user picks a number and presses START
    Menu->>Orch: callback("X")
    Orch->>Scene: run_scenario_X()
    Scene->>Loader: load_scenario("scenarioX")
    Loader-->>Scene: Scenario object
    Scene->>Scene: make window, build objects, game loop
    Scene-->>Menu: QUIT returns to the menu
```

---

## ⚙️ Config-Driven Design

Everything that can be described as data **is** data. A scenario is one JSON key:

```json
"scenario2": {
    "window":  { "title": "Cenario 2", "width": 800, "height": 500, "background": "white", "x_min": 0, "y_min": 0 },
    "physics": { "fps": 30, "number_points": 30 },
    "buttons": [ { "id": "ring", "shape": "rect", "label": "Anel", "center": [70, 460], "width": 100, "heigth": 36 } ],
    "targets": { "radius": 12, "speed": 1, "fill": "darkblue", "image": "images/fish_project.png" }
}
```

### ✏️ Change the game without touching the code

| I want to… | Edit in `config.json` |
|------------|-----------------------|
| 🪟 Resize a window or change its colour | `window.width`, `window.height`, `window.background` |
| 🔘 Move, rename or restyle a button | the button's `center`, `label`, `style` |
| 🎨 Give every button in a scenario the same style | `button_style` |
| 🎯 Have more targets or make them last longer | `targets.count`, `targets.lifetime` |
| 🖼️ Use an image instead of a circle | `targets.image` |
| 🌍 Make gravity stronger | `physics.gravity` |
| 🧱 Design a new map for scenario 4 | `walls` (lists of points), `build_area` |

### 🔑 Config keys

| Key | Required | Becomes |
|-----|:--------:|---------|
| `window` | ✅ | `WindowSettings` |
| `buttons` / `button_style` | ➖ | `ButtonSettings` + `ButtonStyle` |
| `character` | ➖ | `CharacterSettings` |
| `targets` | ➖ | `TargetSettings` |
| `physics`, `hud` | ➖ | Plain dicts of values |
| `trajectory_area`, `build_area`, `walls` | ➖ | Tuples inside `Scenario` |

> ⚠️ `menu` must be the **first** key in the file.

---

## 🧩 Object-Oriented Design

### 🗺️ Class diagram

```mermaid
classDiagram
    class Scenario {
        title
        window
        buttons
        physics
        hud
        character
        targets
        walls
    }
    class WindowSettings {
        width
        height
        title
        +make_window() GraphWin
    }
    class Button {
        +clicked(point) bool
        +activate()
        +deactivate()
        +select()
        +deselect()
    }
    class Target {
        +respawn()
        +step()
        +tick(dt)
        +hit_by(x, y, ball_radius) bool
    }
    class Ball {
        +update(frame_time, shapes)
    }
    class PhysicalBody {
        +bounce_ball(ball)
        +undraw()
    }
    class Character {
        +hand() tuple
        +move(point)
    }

    Scenario *-- WindowSettings
    Scenario "1" *-- "many" ButtonSettings
    ButtonSettings *-- ButtonStyle
    Scenario *-- CharacterSettings
    Scenario *-- TargetSettings

    Button ..> ButtonSettings : built from
    Character ..> CharacterSettings : built from
    Target ..> TargetSettings : built from
    Ball ..> BallSettings : built from
    Ball ..> PhysicalBody : bounces off
```

### 🧠 The main OOP ideas

| Principle | Where it shows up |
|-----------|-------------------|
| 📦 **Separating data from behaviour** | Every object comes in two parts: an immutable **Settings** dataclass (what it *is*) and a class (what it *does*). `ButtonSettings` → `Button`, `TargetSettings` → `Target`… |
| 🔒 **Immutability** | Every Settings type is `@dataclass(frozen=True, slots=True, kw_only=True)`, so configuration can't change by accident while the program runs |
| 🧱 **Composition** | `Scenario` is made of settings objects (`WindowSettings`, a list of `ButtonSettings`, …), and `ButtonSettings` contains a `ButtonStyle` |
| 🎁 **Encapsulation** | Each object draws itself and owns its logic: a `Button` knows if it was clicked, a `Target` knows if it was hit, a `PhysicalBody` knows how to bounce a ball |
| ♻️ **Reuse** | `Target` is a still target (1), a drone on a path (2) and an enemy (4). `PhysicalBody` is both the map's walls and the shape the player draws |
| 🔌 **Loose coupling** | The menu never imports the scenarios. It receives a callback from the orchestrator, and every scenario runs independently |

### 📋 Settings types

| Type | Describes | Main fields |
|------|-----------|-------------|
| 🪟 `WindowSettings` | A window, and creates it with `make_window()` | size, title, background, world coordinates |
| 🎨 `ButtonStyle` | A button's look: normal / inactive / selected | colours, font, sizes |
| 🔘 `ButtonSettings` | One button | `id`, `center`, `shape`, `label`, `style` |
| 🧍 `CharacterSettings` | The stick figure | `position`, `height`, `color` |
| 🎯 `TargetSettings` | Targets, drones and enemies | `radius`, `count`, `lifetime`, `spawn_area`, `image` |
| 🟡 `BallSettings` | The thrown ball | `radius`, `gravity`, `substeps`, `collides` |
| 🎬 `Scenario` | Everything one scenario needs | all of the above |

### 🎨 Objects on screen

| Class | Scenarios | Responsibility |
|-------|:---------:|----------------|
| 🔘 `Button` | all | Clickable polygon with text, in 3 looks |
| 🧍 `Character` | 1, 4 | Stick figure that gives the launch point |
| 🎯 `Target` | 1, 2, 4 | Circle or image, still or following a path |
| 🟡 `Ball` | 1, 4 | Projectile under gravity, can collide |
| 🧱 `PhysicalBody` | 4 | Solid polygon built from points |

---

## 📁 Project Structure

```
📦 project
├── ▶️ main.py
├── 🖌️ graphics.py
├── ⭐ star.csv
├── 🖼️ images/
├── ⚙️ config/
│   ├── config.json
│   ├── loader.py
│   └── types_config.py
├── 🎨 graphical_logic/
│   ├── classes.py
│   └── trajectory_math.py
├── 🎛️ orchestrator/
│   └── orchestrator.py
└── 🎬 scenarios/
    ├── main_menu.py
    ├── scenario_1.py
    ├── scenario_2.py
    └── scenario_4.py
```

---

## ➕ Adding a New Scenario

Thanks to the architecture, this takes **4 steps**:

1. 📄 Add a `"scenarioX"` key to `config.json`.
2. 🧩 If it needs new kinds of data, add a field to `Scenario` and read it in `loader.py`.
3. 🎬 Write `run_scenario_X()` in `scenarios/scenario_X.py`: load → window → objects → loop.
4. ▶️ Register it in `main.py`:
   ```python
   Orchestrator({"1": run_scenario_1, "2": run_scenario_2, "4": run_scenario_4, "X": run_scenario_X})
   ```

---

## 📝 Notes
- 🎨 We built a working version (MVP) first. Changing how things look only means editing the config.
- 🧪 Error handling is still basic. The orchestrator is where better handling will go.
- 🐧 Developed on Fedora (KDE).

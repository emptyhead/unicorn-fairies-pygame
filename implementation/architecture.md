# Project Architecture & Data Flow

> **What this document is for**
> This document maps out the entire architecture of the *Unicorn Fairies* pygame project — what every file does, how the pieces connect, and what happens behind the scenes each time the game runs a frame. It's written for someone learning to code, so every diagram is explained in plain English first.

---

## 📖 How to Read This Document

The diagrams in this document are written in **Mermaid**, a text-based diagram language. If you're viewing this in **VS Code**, install the [Mermaid Preview extension](https://marketplace.visualstudio.com/items?itemName=bierner.markdown-mermaid) to see them rendered. On **GitHub**, they render automatically.

Think of each diagram as a **map** — it shows you the shape of the system rather than every tiny detail.

This document follows the **C4 Model** approach — a simple, widely-used standard for documenting software architecture. It zooms in progressively, like Google Maps:

| Section | Zoom Level | What it shows |
|---------|-----------|---------------|
| [1. System Context](#1-system-context) | 🔭 Far away | What the game is and how the player interacts with it |
| [2. File Structure](#2-file-structure-map) | 🗺️ City level | Which files exist and what each one is responsible for |
| [3. Class Hierarchy](#3-class-hierarchy) | 🏘️ Street level | How the Python classes are related to each other |
| [4. Game Loop](#4-the-game-loop) | 🚶 On foot | The step-by-step cycle that runs 60 times per second |
| [5. State Machine](#5-game-state-machine) | 🔎 Zoomed in | How the game switches between screens (Menu → Playing) |
| [6. Unicorn Wander AI](#6-unicorn-wander-state-machine) | 🔬 Fine detail | How a unicorn decides where to move |
| [7. Data Flow](#7-data-flow-per-frame) | ⏱️ In time | Who calls who during a single frame |
| [8. Entity Relationships](#8-entity-relationships) | 🧬 Under the hood | What data each class stores |

---

## 1. System Context

> **Plain English**: At the highest level, this is a pygame game. The player runs it, sees the window, and interacts with it. The game reads from `settings.py` (configuration) and optionally from `assets/` (image files).

```mermaid
graph TD
    Player["🧑 Player<br/>(You, at the keyboard)"]
    Game["🎮 unicorn-fairies-pygame<br/>(Python / Pygame application)"]
    Settings["⚙️ settings.py<br/>(Screen size, FPS, title)"]
    Assets["🖼️ assets/<br/>(Optional sprite image files)"]

    Player -- "runs the game<br/>presses keys" --> Game
    Game -- "reads config from" --> Settings
    Game -- "loads sprites from (optional)" --> Assets
    Game -- "renders to" --> Screen["🖥️ Display Window"]
```

---

## 2. File Structure Map

> **Plain English**: This shows every file in the project and what it is responsible for. Think of it like a job chart — each file has one main job.

```mermaid
graph TD
    subgraph Root["📁 Project Root"]
        main["main.py<br/>──────────<br/>Entry point.<br/>Creates the Game<br/>and calls run()"]
        settings["src/settings.py<br/>──────────<br/>Global constants:<br/>WIDTH, HEIGHT, FPS,<br/>FULLSCREEN"]
        engine["src/engine.py  ← Game<br/>──────────<br/>Owns the window,<br/>clock, and current<br/>game state"]
        states["src/states.py<br/>──────────<br/>MenuState &<br/>PlayingState —<br/>what is currently<br/>happening"]
    end

    subgraph Entities["📁 src/entities/"]
        base["baseEntity.py ← BaseEntity<br/>──────────<br/>Shared base for all<br/>skreen objects:<br/>image, rect, speed"]
        unicorn["unicorn.py ← Unicorn<br/>──────────<br/>Needs system, wander<br/>AI, sprite drawing"]
        fairy["fairy.py ← Fairy<br/>──────────<br/>Simple entity with<br/>a procedural sprite"]
        factory["sprite_factory.py<br/>──────────<br/>Functions that draw<br/>or load sprites<br/>(unicorns & fairies)"]
        pdata["playerData.py ← PlayerData<br/>──────────<br/>Player's save data:<br/>level, currency,<br/>reputation, lists<br/>of entities"]
        pmanager["playerManager.py ← PlayerManager<br/>──────────<br/>Handles player<br/>actions & progression<br/>logic"]
        init["__init__.py<br/>──────────<br/>Makes all classes<br/>importable from<br/>src.entities.*"]
    end

    main -- "imports" --> engine
    engine -- "imports" --> settings
    engine -- "creates" --> states
    states -- "creates" --> unicorn
    states -- "creates" --> fairy
    unicorn -- "inherits" --> base
    fairy -- "inherits" --> base
    unicorn -- "calls" --> factory
    fairy -- "calls" --> factory
```

> 💡 **Tip**: Notice that `sprite_factory.py` is not a class — it's a collection of *functions*. It's a helper module that both `Unicorn` and `Fairy` use to get their artwork.

---

## 3. Class Hierarchy

> **Plain English**: In Python, classes can *inherit* from other classes — they get all the parent's features for free and can add their own on top. This is called **inheritance**. Below is the family tree of classes in this project.

```mermaid
classDiagram
    direction TB

    class `pygame.sprite.Sprite` {
        +image: Surface
        +rect: Rect
        +update()
    }

    class BaseEntity {
        +image: Surface
        +rect: Rect
        +direction: Vector2
        +speed: int
        +update()
        +draw(surface)
    }

    class Unicorn {
        +name: str
        +description: str
        +cost: int
        +happiness: int
        +love_need: float
        +play_need: float
        +food_need: float
        +sleep_need: float
        +wander_state: str
        +update(delta_time)
        +draw(surface)
        +wander(delta_time)
        +feed(food)
        +give_love()
        +play()
        +sleep()
        +get_status() dict
        +draw_need_bars(surface)
        +draw_info(surface)
    }

    class Fairy {
        +name: str
        +description: str
        +cost: int
        +color: tuple
        +wing_color: tuple
    }

    class PlayerData {
        +level: int
        +currency: int
        +reputation: int
        +decision_history: list
        +unicorns: list
        +fairies: list
        +can_afford(amount) bool
    }

    class PlayerManager {
        +data: PlayerData
        +handle_icon_click(icon_id, cost, effect_value)
        -_apply_decision(icon_id, cost, effect_value)
        -_check_progression()
    }

    `pygame.sprite.Sprite` <|-- BaseEntity : inherits
    BaseEntity <|-- Unicorn : inherits
    BaseEntity <|-- Fairy : inherits
    PlayerManager --> PlayerData : owns / wraps
    PlayerData --> Unicorn : stores list of
    PlayerData --> Fairy : stores list of
```

> 💡 **Key concept**: The arrow `A <|-- B` means "B inherits from A". So `Unicorn` gets everything `BaseEntity` has (image, rect, position) plus its own unicorn-specific features (needs, wander AI, etc.). `BaseEntity` itself inherits from pygame's built-in `Sprite` class.

> 💡 **Note on `PlayerData` / `PlayerManager`**: These are not yet wired into `PlayingState` — they exist as the *planned* data layer for a future save/load system or UI-driven gameplay.

---

## 4. The Game Loop

> **Plain English**: A game runs in a loop — it repeats the same sequence of steps over and over, typically 60 times per second. Each repetition is called a **frame**. This is called the *game loop*.

```mermaid
flowchart TD
    Start(["▶ main.py<br/>game = Game()<br/>game.run()"])

    Init["__init__<br/>• pygame.init()<br/>• Create window (screen)<br/>• Create clock<br/>• Set display flags<br/>• Start in MenuState"]

    LoopStart(["🔁 while self.running"])

    GetEvents["Step 1️⃣ — Collect Events<br/>pygame.event.get()<br/>(keyboard, mouse, window close, etc.)"]

    CheckQuit{"Did user<br/>close window?"}

    StopRunning["self.running = False"]

    DeltaTime["Step 2️⃣ — Tick the Clock<br/>clock.tick(60) → ms since last frame<br/>÷ 1000 → delta_time in seconds<br/>(used to keep movement speed<br/>frame-rate independent)"]

    HandleEvents["Step 3️⃣ — Handle Events<br/>state.handle_events(events)<br/>(e.g. MenuState listens for ENTER key)"]

    Update["Step 4️⃣ — Update<br/>state.update(delta_time)<br/>(move entities, decay needs, run AI)"]

    Draw["Step 5️⃣ — Draw<br/>screen.fill('black')  ← clear last frame<br/>state.draw(screen)   ← draw everything<br/>pygame.display.flip() ← show to player"]

    End(["⏹ pygame.quit()"])

    Start --> Init --> LoopStart
    LoopStart --> GetEvents
    GetEvents --> CheckQuit
    CheckQuit -- "Yes" --> StopRunning --> End
    CheckQuit -- "No" --> DeltaTime
    DeltaTime --> HandleEvents --> Update --> Draw
    Draw --> LoopStart
```

> 💡 **What is `delta_time`?** It's the time (in seconds) since the last frame was drawn. If your computer is fast, frames come quickly and `delta_time` is small. If it's slow, `delta_time` is larger. By multiplying movement by `delta_time`, a unicorn always moves at the same real-world speed regardless of frame rate.

---

## 5. Game State Machine

> **Plain English**: A *state machine* is a way to describe a system that can be in one of a limited set of "states" at a time, and can switch between them based on events. The game is always in exactly one state — either showing the menu, or in the playing screen.

```mermaid
stateDiagram-v2
    direction LR

    [*] --> MenuState : Game starts

    MenuState : 🔵 MenuState
    MenuState : • Draws a blue screen
    MenuState : • Waits for ENTER key

    PlayingState : 🟢 PlayingState
    PlayingState : • Draws the green game world
    PlayingState : • Runs unicorn & fairy logic
    PlayingState : • Updates needs & wander AI

    MenuState --> PlayingState : Player presses ENTER
    PlayingState --> [*] : Player closes window
```

> 💡 **How state switching works**: The `Game` object (in `engine.py`) holds a reference to the current state (`self.state`). When the player presses Enter, `MenuState` calls `self.game.change_state(PlayingState(self.game))`, which simply replaces `self.state` with the new state object. The game loop carries on — it doesn't know or care *which* state it's running, it just calls `handle_events`, `update`, and `draw` on whatever state is active.

---

## 6. Unicorn Wander State Machine

> **Plain English**: Each unicorn has its own mini state machine that controls how it moves around the screen. It has three states: starting idle, then moving toward a target, then pausing after it arrives.

```mermaid
stateDiagram-v2
    direction LR

    [*] --> idle : Unicorn created

    idle : 💤 idle
    idle : Unicorn has just been created
    idle : and hasn't picked a target yet

    moving : 🚶 moving
    moving : Moving toward wander_target
    moving : Speed reduced if sleep_need is high
    moving : Sprite flips left/right based on direction

    paused : ⏸ paused
    paused : Standing still for 1–3 seconds
    paused : Counting down wander_pause_timer

    idle --> moving : Pick a random target position
    moving --> paused : Arrived within 5px of target<br/>(start a random pause timer)
    paused --> moving : Timer expires<br/>(pick a new random target)
```

> 💡 **Sleep affects speed**: When a unicorn's `sleep_need` is high (it's very tired), its wander speed is reduced — down to 25% of normal when fully exhausted. This creates emergent behaviour without extra state.

> 💡 **Sub-pixel movement**: The unicorn tracks its position using a `pygame.Vector2` (floating-point), not just its `rect` (integer pixels). This prevents jittery movement that would occur if you rounded every tiny step to the nearest pixel.

---

## 7. Data Flow Per Frame

> **Plain English**: A *sequence diagram* shows *who calls who*, in order, from top to bottom. Each vertical bar represents a module; arrows show function calls.

```mermaid
sequenceDiagram
    participant ML as main.py
    participant G as Game (engine.py)
    participant S as PlayingState (states.py)
    participant U as Unicorn (unicorn.py)
    participant SF as sprite_factory.py

    Note over ML,G: At startup
    ML->>G: Game()
    G->>S: MenuState(game) — sets self.state

    Note over G,SF: Every frame (60× per second)
    G->>G: pygame.event.get() → events list
    G->>G: clock.tick(60) → delta_time

    G->>S: handle_events(events)
    Note over S: On ENTER key: change_state(PlayingState)

    G->>S: update(delta_time)
    loop For each Unicorn
        S->>U: sync display flags from game
        S->>U: update(delta_time)
        U->>U: Increase love/play/food/sleep needs
        U->>U: Recalculate happiness
        U->>U: wander(delta_time)
        U->>U: Update wander_pos & rect
    end

    G->>G: screen.fill("black")
    G->>S: draw(screen)
    S->>S: screen.fill("darkgreen")
    S->>U: fairy.draw(screen)
    loop For each Unicorn
        S->>U: draw(screen)
        U->>U: surface.blit(image, rect)
        U->>U: draw_need_bars(surface) [if enabled]
        U->>U: draw_info(surface) [if enabled]
    end
    G->>G: pygame.display.flip()

    Note over ML,SF: At startup only — sprite creation
    U-->>SF: create_unicorn_sprite(name, size, colors)
    SF-->>U: returns pygame.Surface
```

---

## 8. Entity Relationships

> **Plain English**: This shows what data each class *stores* and how instances relate to each other. It's a simplified form of an **Entity Relationship Diagram (ERD)**.

```mermaid
erDiagram
    Game {
        Surface screen
        Clock clock
        float delta_time
        bool invert_need_bars
        bool show_need_bars
        bool show_name
        bool show_description
        State state
    }

    PlayingState {
        list unicorns
        Fairy fairy
    }

    Unicorn {
        string name
        string description
        int cost
        int happiness
        float love_need
        float play_need
        float food_need
        float sleep_need
        string wander_state
        Vector2 wander_pos
        Vector2 wander_target
        float wander_pause_timer
        tuple wander_bounds
    }

    Fairy {
        string name
        string description
        int cost
        tuple color
        tuple wing_color
    }

    PlayerData {
        int level
        int currency
        int reputation
        list decision_history
        list unicorns
        list fairies
    }

    PlayerManager {
        PlayerData data
    }

    Game ||--|| PlayingState : "holds current state"
    PlayingState ||--|{ Unicorn : "has 1 or more"
    PlayingState ||--|| Fairy : "has one"
    PlayerManager ||--|| PlayerData : "wraps"
    PlayerData }|--|{ Unicorn : "may store"
    PlayerData }|--|{ Fairy : "may store"
```

---

## 9. Sprite Creation Flow

> **Plain English**: When a `Unicorn` or `Fairy` is created, it needs a visual appearance. This can come from either a hand-drawn image file in `assets/`, or from *procedural generation* — code that draws the sprite using shapes. The factory module handles both cases.

```mermaid
flowchart TD
    subgraph Creation["Creating a Unicorn or Fairy"]
        New["new Unicorn(...) or new Fairy(...)"]
        Flag{use_procedural?}
        Procedural["create_procedural_unicorn()<br/>or create_procedural_fairy()<br/>───────────────────────<br/>Draws using pygame shapes:<br/>ellipses, polygons, circles"]
        AssetLoad["create_unicorn_from_asset()<br/>or create_fairy_from_asset()<br/>───────────────────────<br/>Looks for:<br/>assets/unicorns/name.png<br/>assets/fairies/name.png"]
        FileExists{"File<br/>exists?"}
        Fallback["⚠️ Print warning<br/>Fall back to procedural"]
        Surface["✅ pygame.Surface<br/>Ready to draw to screen"]
    end

    New --> Flag
    Flag -- "True (default)" --> Procedural --> Surface
    Flag -- "False" --> AssetLoad --> FileExists
    FileExists -- "Yes" --> Surface
    FileExists -- "No" --> Fallback --> Procedural
```

---

## 10. Quick Reference: Key Terms

| Term | Plain English |
|------|--------------|
| **Game Loop** | The while loop that runs 60 times per second, handling events, updating logic, and drawing |
| **Delta Time** | Time in seconds since the last frame — used to keep movement speed consistent regardless of FPS |
| **State Machine** | A system where only one "state" is active at a time, and defined rules control switching |
| **Inheritance** | When one class gets all the features of its parent class automatically |
| **Surface** | A pygame image/canvas that you can draw onto — the screen is a Surface |
| **Rect** | A pygame rectangle that stores position (x, y) and size (width, height) |
| **Vector2** | A pygame object holding two floats (x, y) — used for positions and directions |
| **Procedural sprite** | A sprite that is drawn by code (shapes) instead of loaded from an image file |
| **Need / Need decay** | Each unicorn has 4 needs (love, play, food, sleep) that increase over time |
| **wander_bounds** | The (width, height) of the screen area the unicorn is allowed to walk within |

---

*This document was generated to reflect the codebase at the time of writing. As the project grows, update diagrams to reflect new classes, states, or data flows.*

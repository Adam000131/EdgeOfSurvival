# Edge of Survival

A narrative-driven survival game developed using Python, Pygame, and SQLite, featuring branching storylines, dynamic player statistics, inventory management, and persistent game state.

You play as Ethan, the sole survivor of a plane crash deep in the wilderness. Every decision affects your health, energy, hunger, and morale. Make it out alive, get rescued, or uncover the truth behind the crash.

---

## How to Run

**Requirements**
- Python 3.10 or higher
- pygame 2.6.1

**Install dependencies**
```
pip install pygame==2.6.1
```

**Run the game**
```
python main.py
```

---

## Controls

| Key | Action |
|-----|--------|
| `1` `2` `3` | Select a choice |
| `F` | Eat a Food Ration |
| `B` | Use a Bandage |
| `I` | Open full inventory |
| `R` | Restart (on ending screen) |
| `ESC` | Close inventory / Exit game |

You can also click any button with the mouse.

---

## Endings

There are three possible endings depending on your choices throughout the game:

- **Rescue Ending** — Reach the extraction point and get airlifted to safety
- **Truth Ending** — Investigate the radio signal and expose what caused the crash
- **Death Ending** — Run out of health, energy, or food before making it out

There are 11 total ending variations across the three endings, depending on flags set during the run such as whether you helped the injured survivor, activated the emergency beacon early, or found the research notes.

---

## Project Structure

| File | Purpose |
|------|---------|
| `main.py` | Game loop, event list, input handling, rendering |
| `game.py` | Game state, logic functions (apply choice, endings, save/load) |
| `ui.py` | Colours, fonts, all draw functions |
| `player.py` | Player class with stats and inventory |
| `event.py` | GameEvent class |
| `database.py` | SQLite save and load system |

Save data is stored automatically in `save_data.db` after every choice. The game resumes where you left off when reopened.

---

## Audio

Audio files are included in the `audio/` folder in the repository.

| File | Used for |
|------|---------|
| `bg_music.mp3` | Background music during gameplay |
| `click.mp3` | Button click sound |
| `error.mp3` | Played when you select a choice without the required item |
| `death_music.mp3` | Played on the Death Ending screen |
| `victory_music.mp3` | Played on the Rescue and Truth Ending screens |

import pygame
import sys
from player import Player
from event import GameEvent
from database import create_database, save_game, load_game, delete_save

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Load audio (graceful fallback if files are missing)
try:
    pygame.mixer.music.load("audio/bg_music.mp3")
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.play(-1)
except:
    pass

try:
    click_sound = pygame.mixer.Sound("audio/click.mp3")
    click_sound.set_volume(0.6)
except:
    click_sound = None

try:
    error_sound = pygame.mixer.Sound("audio/error.mp3")
    error_sound.set_volume(0.7)
except:
    error_sound = None

try:
    death_sound = pygame.mixer.Sound("audio/death_music.mp3")
    death_sound.set_volume(0.5)
except:
    death_sound = None

try:
    victory_sound = pygame.mixer.Sound("audio/victory_music.mp3")
    victory_sound.set_volume(0.5)
except:
    victory_sound = None

# Window settings
WIDTH = 1200
HEIGHT = 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Edge of Survival")

# Colors
BACKGROUND = (30, 30, 30)
WHITE = (255, 255, 255)
GRAY = (180, 180, 180)
LIGHT_GRAY = (80, 80, 80)
GREEN = (120, 200, 120)
RED = (220, 100, 100)
BLUE = (120, 170, 255)
DARK_PANEL = (45, 45, 45)
BAR_BG = (70, 70, 70)
HEALTH_COLOR = (210, 80, 80)
ENERGY_COLOR = (220, 190, 80)
HUNGER_COLOR = (230, 140, 60)
MORALE_COLOR = (90, 150, 220)

title_font = pygame.font.SysFont("Arial", 48, bold=True)
text_font = pygame.font.SysFont("Arial", 26)
small_font = pygame.font.SysFont("Arial", 22)

choice_buttons = []
inventory_button_rect = None
player = Player()
create_database()
current_event_index = 0
result_message = ""
game_over = False
ending_type = ""
investigated_signal = False
day = 1
inventory_open = False
helped_survivor = False
has_research_notes = False
signal_sent_early = False
low_morale_run = False

# Main game loop
events = [
    GameEvent(
        "Crash Site",
        "Ethan wakes up beside the wreckage of the aircraft. Supplies are scattered around the crash site, but the weather is getting worse. What should he grab first?",
        [
            {
                "text": "Search the crash site for supplies",
                "health": 0, "energy": -10, "hunger": 5, "morale": 5,
                "signal": False,
                "items": {"Food Rations": 1, "Bandages": 1},
                "result": "You find extra supplies, but searching takes energy."
            },
            {
                "text": "Take the emergency radio from the wreckage",
                "health": 0, "energy": -5, "hunger": 5, "morale": 5,
                "signal": False,
                "items": {"Radio Parts": 1},
                "result": "You grab the radio. It may be useful later."
            },
            {
                "text": "Grab extra food from the scattered luggage",
                "health": 0, "energy": -5, "hunger": -5, "morale": 5,
                "signal": False,
                "items": {"Food Rations": 2},
                "result": "You stock up on food before moving on."
            }
        ]
    ),

    GameEvent(
        "Crash Site - Final Decision",
        "The weather is closing in fast. Ethan has one more decision to make before leaving the crash site.",
        [
            {
                "text": "Take the medical supplies from the wreckage",
                "health": 0, "energy": -5, "hunger": 5, "morale": 5,
                "signal": False,
                "items": {"Bandages": 1},
                "new_day": True,
                "result": "You grab the medical kit before heading out."
            },
            {
                "text": "Attempt to start the emergency beacon",
                "health": 0, "energy": -20, "hunger": 5, "morale": 10,
                "signal": False,
                "items": {},
                "new_day": True,
                "flag": "signal_sent_early",
                "result": "The beacon activates briefly. Someone may have picked up the signal."
            },
            {
                "text": "Leave immediately to search for shelter",
                "health": 0, "energy": -5, "hunger": 10, "morale": -5,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You leave quickly, conserving energy but without extra supplies."
            }
        ]
    ),

    GameEvent(
        "Forest Exploration",
        "Ethan enters the dense forest. The trees block most of the light and the path ahead splits in three directions. He needs to decide which way to go.",
        [
            {
                "text": "Take the mountain trail",
                "health": 0, "energy": -15, "hunger": 8, "morale": 5,
                "signal": False,
                "items": {},
                "result": "The mountain trail is tough but gives you a better view of the area."
            },
            {
                "text": "Follow the river path",
                "health": 0, "energy": -10, "hunger": 8, "morale": 5,
                "signal": False,
                "items": {"Clean Water": 1},
                "result": "You follow the river and collect clean water along the way."
            },
            {
                "text": "Stay deeper in the forest",
                "health": -5, "energy": -10, "hunger": 5, "morale": -5,
                "signal": False,
                "items": {"Wood": 1},
                "result": "You gather wood but the dense forest disorients you."
            }
        ]
    ),

    GameEvent(
        "Wild Animal Encounter",
        "While moving through the forest, Ethan suddenly comes face to face with a large animal blocking the path. He has to react fast.",
        [
            {
                "text": "Fight the animal off",
                "health": -20, "energy": -20, "hunger": 8, "morale": -10,
                "signal": False,
                "items": {},
                "next": 4,
                "result": "You drive the animal away but take some injuries in the struggle."
            },
            {
                "text": "Hide and wait for it to pass",
                "health": 0, "energy": -5, "hunger": 8, "morale": 5,
                "signal": False,
                "items": {},
                "next": 5,
                "result": "You stay still and the animal moves on. Smart thinking."
            },
            {
                "text": "Use the flashlight to scare it off",
                "health": 0, "energy": -5, "hunger": 5, "morale": 10,
                "signal": False,
                "items": {},
                "next": 5,
                "requires": "Flashlight",
                "result": "The bright light startles the animal and it runs away."
            }
        ]
    ),

    GameEvent(
        "Injury Recovery",
        "Ethan's injuries from the animal attack are worse than expected. He needs to treat his wounds before he can keep moving.",
        [
            {
                "text": "Rest and treat your wounds properly",
                "health": 15, "energy": -10, "hunger": 15, "morale": 5,
                "signal": False,
                "items": {},
                "requires": "Bandages",
                "consume": {"Bandages": 1},
                "result": "You patch yourself up. The rest helps but hunger sets in."
            },
            {
                "text": "Push through the pain and keep moving",
                "health": -10, "energy": -15, "hunger": 10, "morale": -10,
                "signal": False,
                "items": {},
                "result": "You ignore the pain and push on. It takes a serious toll."
            },
            {
                "text": "Rest without treating the wounds",
                "health": 5, "energy": 10, "hunger": 10, "morale": -5,
                "signal": False,
                "items": {},
                "result": "You rest but the untreated wounds slow your recovery."
            }
        ]
    ),

    GameEvent(
        "Nightfall Approaches",
        "The sun is setting and darkness is closing in fast. Ethan needs to decide how to handle the night in the middle of the forest.",
        [
            {
                "text": "Keep moving through the dark",
                "health": -10, "energy": -20, "hunger": 10, "morale": -5,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You push on but the darkness makes every step risky."
            },
            {
                "text": "Build a fire and rest for the night",
                "health": 5, "energy": 20, "hunger": 10, "morale": 10,
                "signal": False,
                "items": {},
                "new_day": True,
                "requires": "Wood",
                "consume": {"Wood": 1},
                "result": "The fire keeps you warm and you wake up feeling restored."
            },
            {
                "text": "Sleep without shelter and hope for the best",
                "health": -5, "energy": 10, "hunger": 10, "morale": -10,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You rest but the cold night takes a toll on your body and spirit."
            }
        ]
    ),

    GameEvent(
        "River Crossing",
        "A fast-moving river blocks the safest path forward. Heavy rain makes the current stronger.",
        [
            {
                "text": "Attempt to cross immediately",
                "health": -25, "energy": -20, "hunger": 5, "morale": -10,
                "signal": False,
                "items": {},
                "next": 8,
                "new_day": True,
                "result": "The crossing is dangerous and you are injured. You stumble past the storm shelter and keep moving in pain."
            },
            {
                "text": "Search for another route",
                "health": 0, "energy": -15, "hunger": 15, "morale": 0,
                "signal": False,
                "items": {"Clean Water": 1},
                "new_day": True,
                "result": "You find a safer route, but it takes time."
            },
            {
                "text": "Rest before crossing",
                "health": 5, "energy": 10, "hunger": 10, "morale": 5,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You prepare yourself before moving forward."
            }
        ]
    ),

    GameEvent(
        "Storm Shelter",
        "A severe storm begins. Ethan finds a dark cave that might provide shelter.",
        [
            {
                "text": "Enter the cave with the flashlight",
                "health": 0, "energy": 5, "hunger": 5, "morale": 5,
                "signal": False,
                "items": {"Old Rope": 1},
                "new_day": True,
                "requires": "Flashlight",
                "result": "The flashlight helps you safely explore the cave and find old rope."
            },
            {
                "text": "Build shelter outside",
                "health": 5, "energy": -10, "hunger": 8, "morale": 10,
                "signal": False,
                "items": {},
                "new_day": True,
                "requires": "Wood",
                "consume": {"Wood": 1},
                "result": "You use collected wood to build a stronger shelter."
            },
            {
                "text": "Keep moving through the storm",
                "health": -20, "energy": -25, "hunger": 15, "morale": -10,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "The storm badly weakens you."
            }
        ]
    ),

    GameEvent(
        "Abandoned Supplies Cache",
        "While seeking shelter after the storm, Ethan stumbles across an abandoned campsite with a locked supply box. He needs to decide what to do with it.",
        [
            {
                "text": "Take everything from the cache",
                "health": 0, "energy": -10, "hunger": -5, "morale": 5,
                "signal": False,
                "items": {"Food Rations": 2, "Bandages": 1},
                "result": "You load up on everything you can carry. It slows you down but you feel more secure."
            },
            {
                "text": "Take only what you need",
                "health": 0, "energy": -5, "hunger": -5, "morale": 10,
                "signal": False,
                "items": {"Food Rations": 1},
                "result": "You take just enough to keep going. Leaving the rest feels like the right call."
            },
            {
                "text": "Leave it alone and keep moving",
                "health": 0, "energy": -5, "hunger": 8, "morale": -5,
                "signal": False,
                "items": {},
                "result": "You leave the cache untouched. Hunger gnaws at you as you walk away."
            }
        ]
    ),

    GameEvent(
        "Strange Research Notes",
        "Hidden beneath a fallen tree, Ethan finds a waterproof bag containing research notes with coordinates and warnings about the mountain region.",
        [
            {
                "text": "Read the documents carefully",
                "health": 0, "energy": -5, "hunger": 5, "morale": 15,
                "signal": False,
                "items": {"Research Notes": 1},
                "flag": "has_research_notes",
                "result": "The notes hint at a hidden facility nearby. Someone was clearly investigating the area before the crash."
            },
            {
                "text": "Destroy the evidence",
                "health": 0, "energy": -5, "hunger": 5, "morale": -10,
                "signal": False,
                "items": {},
                "result": "You burn the notes. You're not sure why, but it felt like the safer choice."
            },
            {
                "text": "Ignore them and move on",
                "health": 0, "energy": -5, "hunger": 5, "morale": 0,
                "signal": False,
                "items": {},
                "result": "You leave the notes behind and keep pushing forward."
            }
        ]
    ),

    GameEvent(
        "Injured Survivor",
        "Ethan finds another survivor trapped near an abandoned campsite. Helping them could cost supplies, but ignoring them may affect morale.",
        [
            {
                "text": "Help the survivor",
                "health": 0, "energy": -15, "hunger": 5, "morale": 15,
                "signal": False,
                "items": {"Map Fragment": 1},
                "flag": "helped_survivor",
                "result": "The survivor thanks you and mentions a strange radio signal."
            },
            {
                "text": "Ignore the survivor",
                "health": 0, "energy": 0, "hunger": 5, "morale": -20,
                "signal": False,
                "items": {},
                "result": "You save energy, but guilt lowers your morale."
            },
            {
                "text": "Take the survivor's supplies",
                "health": 0, "energy": 5, "hunger": -10, "morale": -30,
                "signal": False,
                "items": {"Food Rations": 1, "Bandages": 1},
                "result": "You gain supplies, but the decision damages morale."
            }
        ]
    ),

    GameEvent(
        "Suspicious Survivor",
        "Ethan encounters a survivor who seems nervous and evasive. Something feels off about them and their intentions are unclear.",
        [
            {
                "text": "Trust them and share information",
                "health": 0, "energy": -5, "hunger": 8, "morale": -10,
                "signal": False,
                "items": {},
                "result": "You share what you know but later regret giving away your position."
            },
            {
                "text": "Avoid them and keep your distance",
                "health": 0, "energy": -10, "hunger": 8, "morale": 5,
                "signal": False,
                "items": {},
                "result": "You slip away carefully. Better safe than sorry."
            },
            {
                "text": "Confront them directly",
                "health": -10, "energy": -15, "hunger": 8, "morale": -15,
                "signal": False,
                "items": {"Food Rations": 1},
                "next": 13,
                "result": "The confrontation turns physical. You win but take damage. The experience shakes you too much to interact with anyone else."
            }
        ]
    ),

    GameEvent(
        "Friendly Survivor",
        "Further along the trail, Ethan comes across a friendly survivor who appears healthy and well-supplied. They seem willing to cooperate.",
        [
            {
                "text": "Travel together for a while",
                "health": 0, "energy": -10, "hunger": 8, "morale": 20,
                "signal": False,
                "items": {},
                "result": "Travelling together lifts your spirits and you feel safer moving forward."
            },
            {
                "text": "Trade supplies with them",
                "health": 0, "energy": -5, "hunger": -10, "morale": 10,
                "signal": False,
                "items": {"Bandages": 1},
                "result": "You trade fairly and both walk away better off."
            },
            {
                "text": "Separate and continue alone",
                "health": 0, "energy": -5, "hunger": 8, "morale": -5,
                "signal": False,
                "items": {},
                "result": "You decide to keep moving alone. It feels lonelier but safer."
            }
        ]
    ),

    GameEvent(
        "Mysterious Radio Signal",
        "Several days later, Ethan receives a repeating radio signal from deep within the mountains. It may lead to answers, but it is dangerous.",
        [
            {
                "text": "Investigate the mysterious signal",
                "health": 0, "energy": -20, "hunger": 10, "morale": 10,
                "signal": True,
                "items": {"Research Notes": 1},
                "new_day": True,
                "result": "You decide to investigate the signal and search for the truth."
            },
            {
                "text": "Ignore the signal and focus on rescue",
                "health": 0, "energy": -10, "hunger": 5, "morale": 5,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You ignore the signal and continue toward the rescue route."
            },
            {
                "text": "Rest before deciding",
                "health": 10, "energy": 15, "hunger": 15, "morale": 0,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You rest, but lose valuable time."
            }
        ]
    ),

    GameEvent(
        "Research Station",
        "Ethan reaches the abandoned research station hidden in the mountains. Inside, damaged equipment and old records suggest the crash may not have been accidental.",
        [
            {
                "text": "Search the laboratory",
                "health": 0, "energy": -15, "hunger": 8, "morale": 10,
                "signal": False,
                "items": {"Research Notes": 1},
                "new_day": True,
                "result": "You discover documents explaining the cause of the crash."
            },
            {
                "text": "Activate the emergency transmitter",
                "health": 0, "energy": -20, "hunger": 5, "morale": 15,
                "signal": False,
                "items": {"Signal Data": 1},
                "new_day": True,
                "requires": "Radio Parts",
                "consume": {"Radio Parts": 1},
                "result": "You repair the transmitter using radio parts and send out the hidden evidence."
            },
            {
                "text": "Leave quickly before the station becomes unsafe",
                "health": 0, "energy": -10, "hunger": 5, "morale": 0,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You escape the station but leave some answers behind."
            }
        ]
    ),

    GameEvent(
        "Rescue Extraction Point",
        "Ethan reaches a high ridge near the forest edge. The area gives him a better chance of being seen by rescue teams, but the weather is still dangerous.",
        [
            {
                "text": "Signal for rescue using the emergency radio",
                "health": 0, "energy": -10, "hunger": 5, "morale": 15,
                "signal": False,
                "items": {},
                "new_day": True,
                "requires": "Emergency Radio",
                "result": "You use the emergency radio to send a clear rescue signal from the ridge."
            },
            {
                "text": "Climb higher for better visibility",
                "health": -10, "energy": -20, "hunger": 8, "morale": 10,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You gain visibility, but the climb is dangerous."
            },
            {
                "text": "Wait and conserve energy",
                "health": 5, "energy": 10, "hunger": 15, "morale": -5,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You conserve energy, but hunger increases while waiting."
            }
        ]
    ),

    GameEvent(
        "Final Journey",
        "Ethan reaches the final stage of survival. His choices and condition now determine whether he survives, dies, or uncovers the truth.",
        [
            {
                "text": "Push forward carefully",
                "health": 0, "energy": -15, "hunger": 10, "morale": 5,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You carefully make your way toward the final destination."
            },
            {
                "text": "Rush forward without resting",
                "health": -20, "energy": -25, "hunger": 10, "morale": -5,
                "signal": False,
                "items": {},
                "new_day": True,
                "result": "You move quickly, but your body suffers."
            },
            {
                "text": "Use remaining supplies before moving",
                "health": 10, "energy": 10, "hunger": -15, "morale": 5,
                "signal": False,
                "items": {},
                "new_day": True,
                "requires": "Food Rations",
                "consume": {"Food Rations": 1},
                "result": "You use your supplies and prepare for the final stretch."
            }
        ]
    )
]


def draw_text_wrapped(text, font, color, x, y, max_width, line_spacing=32):
    words = text.split(" ")
    line = ""

    for word in words:
        test_line = line + word + " "
        if font.size(test_line)[0] <= max_width:
            line = test_line
        else:
            screen.blit(font.render(line, True, color), (x, y))
            y += line_spacing
            line = word + " "

    if line:
        screen.blit(font.render(line, True, color), (x, y))

def draw_icon(icon, x, y, color):
    cx = x + 10
    cy = y + 10

    if icon == "health":
        pygame.draw.polygon(screen, color, [(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)])

    elif icon == "energy":
        pygame.draw.polygon(screen, color, [
            (cx + 2, cy - 10),
            (cx - 5, cy + 1),
            (cx + 1, cy + 1),
            (cx - 2, cy + 10),
            (cx + 5, cy - 1),
            (cx - 1, cy - 1)
        ])

    elif icon == "hunger":
        pygame.draw.circle(screen, color, (cx, cy), 9)
        pygame.draw.circle(screen, DARK_PANEL, (cx, cy), 5)

    elif icon == "morale":
        pygame.draw.circle(screen, color, (cx, cy), 9, 2)
        pygame.draw.circle(screen, color, (cx - 3, cy - 2), 2)
        pygame.draw.circle(screen, color, (cx + 3, cy - 2), 2)
        pygame.draw.circle(screen, color, (cx - 3, cy + 3), 2)
        pygame.draw.circle(screen, color, (cx, cy + 4), 2)
        pygame.draw.circle(screen, color, (cx + 3, cy + 3), 2)

def draw_item_icon(item_name, x, y):
    cx = x + 9
    cy = y + 9

    if item_name == "Flashlight":
        pygame.draw.rect(screen, (220, 200, 80), (cx - 3, cy - 8, 6, 12))
        pygame.draw.polygon(screen, (220, 200, 80), [(cx - 6, cy + 4), (cx + 6, cy + 4), (cx + 4, cy + 10), (cx - 4, cy + 10)])

    elif item_name == "Bandages":
        pygame.draw.rect(screen, WHITE, (cx - 8, cy - 3, 16, 6))
        pygame.draw.rect(screen, WHITE, (cx - 3, cy - 8, 6, 16))

    elif item_name == "Food Rations":
        pygame.draw.circle(screen, (120, 200, 120), (cx, cy), 8)
        pygame.draw.circle(screen, (80, 150, 80), (cx, cy), 4)

    elif item_name == "Emergency Radio":
        pygame.draw.rect(screen, (120, 170, 255), (cx - 7, cy - 4, 14, 10))
        pygame.draw.circle(screen, (120, 170, 255), (cx + 4, cy - 7), 2)

    elif item_name == "Wood":
        pygame.draw.rect(screen, (160, 100, 50), (cx - 8, cy - 4, 16, 8), border_radius=2)

    elif item_name == "Radio Parts":
        pygame.draw.rect(screen, GRAY, (cx - 7, cy - 6, 14, 12))
        pygame.draw.circle(screen, BACKGROUND, (cx - 3, cy), 2)
        pygame.draw.circle(screen, BACKGROUND, (cx + 3, cy), 2)

    elif item_name == "Clean Water":
        pygame.draw.polygon(screen, (80, 180, 220), [(cx, cy - 9), (cx + 7, cy + 4), (cx - 7, cy + 4)])

    elif item_name == "Old Rope":
        pygame.draw.arc(screen, (180, 140, 80), (cx - 7, cy - 7, 14, 14), 0, 3.14, 3)
        pygame.draw.arc(screen, (180, 140, 80), (cx - 4, cy - 3, 10, 10), 3.14, 6.28, 3)

    elif item_name == "Map Fragment":
        pygame.draw.rect(screen, (220, 190, 130), (cx - 7, cy - 8, 14, 16))
        pygame.draw.line(screen, (160, 130, 80), (cx - 4, cy - 3), (cx + 4, cy - 3), 1)
        pygame.draw.line(screen, (160, 130, 80), (cx - 4, cy + 2), (cx + 4, cy + 2), 1)

    elif item_name == "Research Notes":
        pygame.draw.rect(screen, WHITE, (cx - 6, cy - 8, 12, 16))
        pygame.draw.line(screen, BACKGROUND, (cx - 3, cy - 4), (cx + 3, cy - 4), 1)
        pygame.draw.line(screen, BACKGROUND, (cx - 3, cy), (cx + 3, cy), 1)
        pygame.draw.line(screen, BACKGROUND, (cx - 3, cy + 4), (cx + 3, cy + 4), 1)

    elif item_name == "Signal Data":
        pygame.draw.arc(screen, (90, 150, 220), (cx - 8, cy - 8, 16, 16), 0.5, 2.6, 2)
        pygame.draw.arc(screen, (90, 150, 220), (cx - 5, cy - 5, 10, 10), 0.5, 2.6, 2)
        pygame.draw.circle(screen, (90, 150, 220), (cx, cy + 3), 2)

    else:
        pygame.draw.rect(screen, GRAY, (cx - 6, cy - 6, 12, 12))


def draw_stat_bar(label, value, max_value, x, y, color, icon):
    draw_icon(icon, x, y, color)

    label_text = small_font.render(f"{label}: {value}/{max_value}", True, WHITE)
    screen.blit(label_text, (x + 28, y))

    bar_x = x
    bar_y = y + 28
    bar_width = 260
    bar_height = 18

    pygame.draw.rect(screen, BAR_BG, (bar_x, bar_y, bar_width, bar_height), border_radius=5)

    fill_width = int((value / max_value) * bar_width)
    pygame.draw.rect(screen, color, (bar_x, bar_y, fill_width, bar_height), border_radius=5)

    pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2, border_radius=5)


def determine_ending():
    global ending_type, result_message

    if player.health <= 0 or player.energy <= 0 or player.hunger >= 100:
        ending_type = "DEATH ENDING"
        if player.hunger >= 100:
            result_message = "Starvation sets in. Ethan's body gives out before rescue ever came. He had the strength to survive the crash, but not the food to survive the wilderness."
        elif player.energy <= 0:
            result_message = "Exhaustion finally takes over. Ethan can no longer move. He sits down against a tree and does not get back up. The wilderness claims him quietly."
        else:
            result_message = "Ethan's injuries finally overwhelm him. He collapses deep in the wilderness, too far from anyone to help. The crash took everything in the end."

    elif investigated_signal:
        ending_type = "TRUTH ENDING"
        if has_research_notes and helped_survivor:
            result_message = "Ethan broadcasts everything from the transmitter — the station's hidden files, the research notes he found in the forest, and what the survivor he helped told him. The evidence is overwhelming. The truth behind the crash cannot be buried."
        elif has_research_notes:
            result_message = "Armed with both the station's data and the notes he discovered earlier, Ethan pieces together the full story and broadcasts it before rescue arrives. The crash was no accident."
        elif helped_survivor:
            result_message = "The survivor's information helped Ethan find exactly what he needed inside the station. He activates the transmitter and gets the truth out before rescue teams close in."
        else:
            result_message = "Ethan activates the transmitter and broadcasts the hidden evidence. The truth behind the aircraft crash is finally out, and the world will hear it."

    else:
        ending_type = "RESCUE ENDING"
        if signal_sent_early and helped_survivor:
            result_message = "Ethan reaches the extraction point to find a rescue team already waiting. The beacon he activated at the crash site brought them here, and the survivor he helped had radioed his direction along the way. He never had to face this alone."
        elif signal_sent_early:
            result_message = "Ethan reaches the extraction point and a rescue team is already there. The emergency beacon he activated at the crash site guided them straight to him. His first decision made all the difference."
        elif helped_survivor:
            result_message = "Ethan is rescued at the extraction point. He later learns the survivor he helped had managed to radio his location to a passing search team. A small act of kindness brought him home."
        else:
            result_message = "Ethan reaches the extraction point and is airlifted to safety. Battered and exhausted, the ordeal is finally over. He survived on his own terms."

def save_current_game():
    save_game(
        player,
        current_event_index,
        investigated_signal,
        game_over,
        ending_type,
        result_message,
        day,
        helped_survivor,
        has_research_notes,
        signal_sent_early,
        low_morale_run
    )

def apply_choice(choice):
    global result_message, current_event_index, game_over, investigated_signal, day, helped_survivor, has_research_notes, signal_sent_early, low_morale_run

    required_item = choice.get("requires")

    if required_item and not player.has_item(required_item):
        result_message = f"You need {required_item} to choose this option."
        if error_sound:
            error_sound.play()
        save_current_game()
        return

    for item, amount in choice.get("consume", {}).items():
        player.remove_item(item, amount)

    player.update_stats(
        health=choice["health"],
        energy=choice["energy"],
        hunger=choice["hunger"],
        morale=choice["morale"]
    )

    if choice["signal"]:
        investigated_signal = True

    flag = choice.get("flag")
    if flag == "helped_survivor":
        helped_survivor = True
    elif flag == "has_research_notes":
        has_research_notes = True
    elif flag == "signal_sent_early":
        signal_sent_early = True

    reward_text = ""

    for item, amount in choice.get("items", {}).items():
        player.add_item(item, amount)
        reward_text += f" Gained {amount} {item}."

    result_message = choice["result"] + reward_text

    if choice.get("new_day"):
        day += 1

    if player.morale < 20:
        low_morale_run = True

    if events[current_event_index].title == "Rescue Extraction Point" and signal_sent_early:
        player.update_stats(morale=10)

    if player.health <= 0 or player.energy <= 0 or player.hunger >= 100:
        game_over = True
        determine_ending()
        pygame.mixer.music.stop()
        if ending_type == "DEATH ENDING":
            if death_sound:
                death_sound.play()
        else:
            if victory_sound:
                victory_sound.play()
        save_current_game()
        return

    next_index = choice.get("next")
    if next_index is not None:
        current_event_index = next_index
    elif events[current_event_index].title == "Mysterious Radio Signal":
        if investigated_signal:
            current_event_index = 14
        else:
            current_event_index = 15
    elif events[current_event_index].title in ["Research Station", "Rescue Extraction Point"]:
        current_event_index = 16
    else:
        current_event_index += 1

    if current_event_index >= len(events):
        game_over = True
        determine_ending()
        pygame.mixer.music.stop()
        if ending_type == "DEATH ENDING":
            if death_sound:
                death_sound.play()
        else:
            if victory_sound:
                victory_sound.play()

    save_current_game()   


def restart_game():
    global player, current_event_index, result_message, game_over, ending_type, investigated_signal, day, helped_survivor, has_research_notes, signal_sent_early, low_morale_run

    player = Player()
    current_event_index = 0
    result_message = ""
    game_over = False
    ending_type = ""
    investigated_signal = False
    day = 1
    helped_survivor = False
    has_research_notes = False
    signal_sent_early = False
    low_morale_run = False
    delete_save()
    pygame.mixer.stop()
    try:
        pygame.mixer.music.load("audio/bg_music.mp3")
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
    except:
        pass

def load_saved_game():
    global current_event_index, investigated_signal, game_over, ending_type, result_message, day, helped_survivor, has_research_notes, signal_sent_early, low_morale_run

    data = load_game()

    if data is None:
        return

    player.set_stats(
        data["health"],
        data["energy"],
        data["hunger"],
        data["morale"]
    )

    player.set_inventory(data["inventory"])

    current_event_index = data["current_event_index"]
    investigated_signal = data["investigated_signal"]
    game_over = data["game_over"]
    ending_type = data["ending_type"]
    result_message = data["result_message"]
    day = data["day"]
    helped_survivor = data["helped_survivor"]
    has_research_notes = data["has_research_notes"]
    signal_sent_early = data["signal_sent_early"]
    low_morale_run = data["low_morale_run"]    

load_saved_game()

running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if inventory_open:
                if event.key == pygame.K_i or event.key == pygame.K_ESCAPE:
                    if click_sound: click_sound.play()
                    inventory_open = False
            elif game_over:
                if event.key == pygame.K_r:
                    if click_sound: click_sound.play()
                    restart_game()
                elif event.key == pygame.K_ESCAPE:
                    if click_sound: click_sound.play()
                    running = False
            else:
                current_event = events[current_event_index]

                if event.key == pygame.K_1:
                    if click_sound: click_sound.play()
                    apply_choice(current_event.choices[0])
                elif event.key == pygame.K_2:
                    if click_sound: click_sound.play()
                    apply_choice(current_event.choices[1])
                elif event.key == pygame.K_3:
                    if click_sound: click_sound.play()
                    apply_choice(current_event.choices[2])
                elif event.key == pygame.K_f:
                    if click_sound: click_sound.play()
                    result_message = player.use_food()
                    save_current_game()
                elif event.key == pygame.K_b:
                    if click_sound: click_sound.play()
                    result_message = player.use_bandage()
                    save_current_game()
                elif event.key == pygame.K_i:
                    if click_sound: click_sound.play()
                    inventory_open = True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()

            if inventory_open:
                close_rect = pygame.Rect(350, 620, 500, 38)
                if close_rect.collidepoint(mouse_pos):
                    if click_sound: click_sound.play()
                    inventory_open = False
            elif not game_over:
                if inventory_button_rect and inventory_button_rect.collidepoint(mouse_pos):
                    if click_sound: click_sound.play()
                    inventory_open = True

                for index, button_rect in enumerate(choice_buttons):
                    if button_rect.collidepoint(mouse_pos):
                        if click_sound: click_sound.play()
                        current_event = events[current_event_index]
                        apply_choice(current_event.choices[index])
                        break
            elif game_over:
                restart_btn = pygame.Rect(350, 596, 240, 44)
                exit_btn = pygame.Rect(610, 596, 240, 44)
                if restart_btn.collidepoint(mouse_pos):
                    if click_sound: click_sound.play()
                    restart_game()
                elif exit_btn.collidepoint(mouse_pos):
                    if click_sound: click_sound.play()
                    running = False            

    screen.fill(BACKGROUND)

    title_text = title_font.render("EDGE OF SURVIVAL", True, WHITE)
    screen.blit(title_text, (370, 18))

    day_text = small_font.render(f"Day: {day}", True, GRAY)
    screen.blit(day_text, (70, 78))

    location_index = min(current_event_index, len(events) - 1)
    location_label = small_font.render(f"Location: {events[location_index].title}", True, GRAY)
    screen.blit(location_label, (1130 - location_label.get_width(), 78))

    pygame.draw.rect(screen, DARK_PANEL, (50, 105, 360, 305), border_radius=10)
    pygame.draw.rect(screen, DARK_PANEL, (680, 105, 430, 305), border_radius=10)
    stats_title = text_font.render("PLAYER STATUS", True, WHITE)
    screen.blit(stats_title, (70, 120))

    draw_stat_bar("Health", player.health, 100, 70, 165, HEALTH_COLOR, "health")
    draw_stat_bar("Energy", player.energy, 100, 70, 225, ENERGY_COLOR, "energy")
    draw_stat_bar("Hunger", player.hunger, 100, 70, 285, HUNGER_COLOR, "hunger")
    draw_stat_bar("Morale", player.morale, 100, 70, 345, MORALE_COLOR, "morale")

    inventory_title = text_font.render("INVENTORY", True, WHITE)
    screen.blit(inventory_title, (710, 120))

    inventory_hint = small_font.render("F = Eat Food  |  B = Use Bandage", True, GRAY)
    screen.blit(inventory_hint, (710, 148))

    y = 178
    max_visible = 7
    items_list = list(player.inventory.items())

    for item, quantity in items_list[:max_visible]:
        draw_item_icon(item, 710, y)
        item_text = small_font.render(
            f"{item} x{quantity}",
            True,
            GRAY
        )
        screen.blit(item_text, (733, y + 2))
        y += 30

    if len(items_list) > max_visible:
        inventory_button_rect = pygame.Rect(920, 382, 180, 26)
        mouse_pos = pygame.mouse.get_pos()
        inv_btn_color = (110, 110, 110) if inventory_button_rect.collidepoint(mouse_pos) else LIGHT_GRAY
        pygame.draw.rect(screen, inv_btn_color, inventory_button_rect, border_radius=5)
        view_text = small_font.render(f"View All ({len(items_list)} items)  I", True, WHITE)
        screen.blit(view_text, (926, 382 + (26 - view_text.get_height()) // 2))
    else:
        inventory_button_rect = None    

    if game_over:
        modal_rect = pygame.Rect(250, 180, 700, 470)
        pygame.draw.rect(screen, (25, 25, 25), modal_rect, border_radius=12)
        pygame.draw.rect(screen, WHITE, modal_rect, 2, border_radius=12)

        color = RED if ending_type == "DEATH ENDING" else GREEN if ending_type == "RESCUE ENDING" else BLUE
        ending_title = title_font.render(ending_type, True, color)
        screen.blit(ending_title, (modal_rect.x + (modal_rect.width - ending_title.get_width()) // 2, modal_rect.y + 20))

        pygame.draw.line(screen, LIGHT_GRAY, (modal_rect.x + 20, modal_rect.y + 78), (modal_rect.x + 680, modal_rect.y + 78), 1)

        draw_text_wrapped(result_message, small_font, WHITE, modal_rect.x + 20, modal_rect.y + 92, 660)

        pygame.draw.line(screen, LIGHT_GRAY, (modal_rect.x + 20, modal_rect.y + 240), (modal_rect.x + 680, modal_rect.y + 240), 1)

        stats_label = text_font.render("FINAL STATISTICS", True, WHITE)
        screen.blit(stats_label, (modal_rect.x + 20, modal_rect.y + 256))

        stats = [
            ("Health", player.health),
            ("Energy", player.energy),
            ("Hunger", player.hunger),
            ("Morale", player.morale)
        ]

        sy = modal_rect.y + 300
        for label, value in stats:
            stat_text = small_font.render(f"{label}", True, GRAY)
            stat_val = small_font.render(f"{value} / 100", True, WHITE)
            screen.blit(stat_text, (modal_rect.x + 30, sy))
            screen.blit(stat_val, (modal_rect.x + 200, sy))
            sy += 30

        mouse_pos = pygame.mouse.get_pos()

        restart_btn = pygame.Rect(350, 596, 240, 44)
        restart_color = (110, 110, 110) if restart_btn.collidepoint(mouse_pos) else LIGHT_GRAY
        pygame.draw.rect(screen, restart_color, restart_btn, border_radius=8)
        restart_num = text_font.render("1", True, WHITE)
        restart_text = text_font.render("Restart Game", True, WHITE)
        screen.blit(restart_num, (restart_btn.x + 14, restart_btn.y + (restart_btn.height - restart_num.get_height()) // 2))
        pygame.draw.line(screen, WHITE, (restart_btn.x + 36, restart_btn.y + 8), (restart_btn.x + 36, restart_btn.y + 36), 1)
        screen.blit(restart_text, (restart_btn.x + 46, restart_btn.y + (restart_btn.height - restart_text.get_height()) // 2))

        exit_btn = pygame.Rect(610, 596, 240, 44)
        exit_color = (110, 110, 110) if exit_btn.collidepoint(mouse_pos) else LIGHT_GRAY
        pygame.draw.rect(screen, exit_color, exit_btn, border_radius=8)
        exit_num = text_font.render("2", True, WHITE)
        exit_text = text_font.render("Exit Game", True, WHITE)
        screen.blit(exit_num, (exit_btn.x + 14, exit_btn.y + (exit_btn.height - exit_num.get_height()) // 2))
        pygame.draw.line(screen, WHITE, (exit_btn.x + 36, exit_btn.y + 8), (exit_btn.x + 36, exit_btn.y + 36), 1)
        screen.blit(exit_text, (exit_btn.x + 46, exit_btn.y + (exit_btn.height - exit_text.get_height()) // 2))

    else:
        current_event = events[current_event_index]

        pygame.draw.rect(screen, DARK_PANEL, (50, 425, 1060, 115), border_radius=10)

        event_title = text_font.render(current_event.title.upper(), True, WHITE)
        screen.blit(event_title, (70, 440))

        display_description = current_event.description

        if current_event.title == "Mysterious Radio Signal" and helped_survivor:
            display_description = "Several days later, Ethan receives a repeating radio signal from deep within the mountains. The survivor you helped earlier mentioned hearing something like this. It may lead to answers, but the journey is dangerous."
        elif current_event.title == "Research Station" and has_research_notes:
            display_description = "Ethan reaches the abandoned research station. The notes he found earlier match the coordinates exactly. He already knows what to look for inside."
        elif current_event.title == "Rescue Extraction Point" and signal_sent_early:
            display_description = "Ethan reaches the high ridge. In the distance he can already see signs of a search team. The beacon he activated at the crash site may have paid off."
        elif current_event.title == "Final Journey" and low_morale_run:
            display_description = "Ethan reaches the final stage of survival, but the journey has broken him mentally. His exhaustion makes every step harder. He needs to dig deep to make it through."

        draw_text_wrapped(display_description, small_font, GRAY, 70, 485, 1000)

        pygame.draw.rect(screen, DARK_PANEL, (50, 555, 1060, 85), border_radius=10)

        result_label = small_font.render("Previous Result:", True, GRAY)
        screen.blit(result_label, (70, 565))

        if result_message:
            draw_text_wrapped(result_message, small_font, GREEN, 70, 590, 950, line_spacing=26)
        else:
            no_result = small_font.render("None yet", True, GRAY)
            screen.blit(no_result, (70, 590))

        save_text = small_font.render("Autosaved.", True, GRAY)
        screen.blit(save_text, (1010, 565))

        choices_title = text_font.render("PLAYER CHOICES", True, WHITE)
        screen.blit(choices_title, (70, 657))

        ethan_prompt = small_font.render("What should Ethan do?", True, GRAY)
        screen.blit(ethan_prompt, (70, 684))

        choice_buttons.clear()

        y = 714
        for index, choice in enumerate(current_event.choices):
            choice_rect = pygame.Rect(70, y - 5, 900, 35)
            choice_buttons.append(choice_rect)
            mouse_pos = pygame.mouse.get_pos()

            if choice_rect.collidepoint(mouse_pos):
                button_color = (110, 110, 110)
            else:
                button_color = (80, 80, 80)

            pygame.draw.rect(screen, button_color, choice_rect, border_radius=8)

            choice_text = small_font.render(f"{index + 1}. {choice['text']}", True, WHITE)
            screen.blit(choice_text, (85, y))
            y += 43   

    if inventory_open:
        overlay_rect = pygame.Rect(300, 130, 600, 520)
        pygame.draw.rect(screen, (25, 25, 25), overlay_rect, border_radius=12)
        pygame.draw.rect(screen, WHITE, overlay_rect, 2, border_radius=12)

        overlay_title = text_font.render("FULL INVENTORY", True, WHITE)
        screen.blit(overlay_title, (overlay_rect.x + 20, overlay_rect.y + 18))

        pygame.draw.line(screen, LIGHT_GRAY, (overlay_rect.x + 20, overlay_rect.y + 52), (overlay_rect.x + 580, overlay_rect.y + 52), 1)

        oy = overlay_rect.y + 65
        for item, quantity in player.inventory.items():
            draw_item_icon(item, overlay_rect.x + 20, oy)
            item_line = small_font.render(f"{item}  x{quantity}", True, GRAY)
            screen.blit(item_line, (overlay_rect.x + 48, oy + 2))
            oy += 34

        close_rect = pygame.Rect(350, 620, 500, 38)
        mouse_pos = pygame.mouse.get_pos()
        close_btn_color = (110, 110, 110) if close_rect.collidepoint(mouse_pos) else LIGHT_GRAY
        pygame.draw.rect(screen, close_btn_color, close_rect, border_radius=8)
        close_text = small_font.render("Close Inventory  ( I  or  ESC )", True, WHITE)
        screen.blit(close_text, (close_rect.x + (close_rect.width - close_text.get_width()) // 2, close_rect.y + 8))

    pygame.display.flip()

pygame.quit()
sys.exit()
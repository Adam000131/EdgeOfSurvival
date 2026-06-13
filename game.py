import pygame
from player import Player
from database import save_game, load_game, delete_save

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

events = None
error_sound = None
death_sound = None
victory_sound = None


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

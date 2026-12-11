from swgoh_comlink import SwgohComlink
import os
from colorama import Fore, init

# Paste in terminal before running program
# source .venv/bin/activate

# Enter in terminal to start Comlink Server
# sudo docker start swgoh-comlink

def clear_screen() -> None:
    os.system("clear" if os.name == "nt" else "clear")


def localizationData(comlink):
    localizationDictionary = {}

    localization = comlink.get_localization(locale="ENG_US", unzip=True)
    english_text = localization["Loc_ENG_US.txt"]

    for line in english_text.splitlines():
        if "|" in line:
            key, name = line.split("|", 1)

            key = key.strip()
            name = name.strip()

            if key.startswith("UNIT_") and key.endswith("_NAME"):
                localizationDictionary[key] = name

    return localizationDictionary


def createCharacterDictionary(localizationData, characterData):
    character_dictionary = {}

    for baseId, nameKey in characterData.items():
        if nameKey in localizationData:
            name = localizationData[nameKey]

            name = name.lower().strip()

            character_dictionary[baseId] = name

    return character_dictionary


def gameData(comlink):
    characterNames = {}

    game_data = comlink.get_game_data(request_segment=3, include_pve_units=False)

    units = game_data["units"]

    for unit in units:
        id = unit.get("baseId")
        nameKey = unit.get("nameKey")

        if id not in characterNames:
            characterNames[id] = nameKey

    return characterNames


def userRoster(player, characterDict):
    usersRoster = {}

    for character in player["rosterUnit"]:
        definitionId = character["definitionId"]
        starLevel = character["currentRarity"]
        level = character["currentLevel"]
        gear = character["currentTier"]

        id = definitionId.split(":", 1)[0]

        if id in characterDict:
            name = characterDict[id]

        usersRoster[id] = [name, starLevel, level, gear]

    return usersRoster


def retrieveUnit(roster, choice):
    """
    Purpose: Return a list of the characters data of chosen character

    Parameters:
        roster: Users Roster
        choice: Users Choice

    return:
        list of character info in this order [name, starLevel, level, gear]
    """
    for _, units in roster.items():
        name = units[0]
        starLevel = units[1]
        level = units[2]
        gear = units[3]

        if name == choice:
            return [name, starLevel, level, gear]


def shardsNeeded(star, shard):
    """
    Purpose:
        Calculate shards needed from shards have and current star level

    Parameters:
        star: current star level of unit
        shard: current amount of shards from unit

    return:
        shards needed to get 7 star, if they have enough it will output as 0
    """

    total_shards = 0
    if star == 0:
        total_shards = 330 - shard
    elif star == 1:
        total_shards = 320 - shard
    elif star == 2:
        total_shards = 305 - shard
    elif star == 3:
        total_shards = 280 - shard
    elif star == 4:
        total_shards = 250 - shard
    elif star == 5:
        total_shards = 185 - shard
    elif star == 6:
        total_shards = 100 - shard
    elif star == 7:
        total_shards = 0

    if total_shards < 0:
        total_shards = 0

    return total_shards




def main(): 

    init(autoreset=True)

    # ally_code = 737667144

    ally_code = input('Enter Ally Code\n> ')

    if ally_code == '1':
        ally_code = 737667144

    print(Fore.YELLOW + 'Loading Game Data...', end="\r")

    with SwgohComlink(url="http://localhost:3200") as comlink:
        player = comlink.get_player(allycode=ally_code)

        characterNames = gameData(comlink)
        print(Fore.YELLOW + 'Running localization Data...', end="\r")
        localizationName = localizationData(comlink)

    characterDictionary = createCharacterDictionary(localizationName, characterNames)

    print(Fore.YELLOW + 'Collecting Player Data...', end="\r")
    roster = userRoster(player, characterDictionary)

    print(Fore.GREEN + 'Data Loaded                     ')

    player_name = player.get("name")

    print(f'\nWelcome {player_name}!')
    choice = input("Enter character Name\n> ").lower().strip()

    chosenUnit = retrieveUnit(roster, choice)

    name = chosenUnit[0].capitalize()
    starLevel = chosenUnit[1]

    print(f'\n{name}:\n{starLevel} stars')
    shards = input('\nEnter current shard count\n> ')






if __name__ == "__main__":
    main()
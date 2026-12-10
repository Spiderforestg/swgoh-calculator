from swgoh_comlink import SwgohComlink
import os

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




def main(): 

    ally_code = 737667144

    with SwgohComlink(url="http://localhost:3200") as comlink:
        player = comlink.get_player(allycode=ally_code)

        characterNames = gameData(comlink)
        localizationName = localizationData(comlink)

    characterDictionary = createCharacterDictionary(localizationName, characterNames)


    print("Player name:", player.get("name"))

if __name__ == "__main__":
    main()
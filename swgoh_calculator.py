"""
Purpose:
    Enter in a character from your swgoh roster, and it will calculate the amount
    of days left to unlock the character at 7*

Author:
    Forest Wedge

Class:
    cse111
"""

from swgoh_comlink import SwgohComlink
from colorama import Fore, init
import math
from datetime import datetime
import json

# Paste in terminal before running program
# source venv/bin/activate

# Enter in terminal to start Comlink Server
# sudo docker start swgoh-comlink


def localizationData(comlink):
    """
    Purpose:
        Retrieve Localization Data from swgoh

    parameters:
        comlink: swgoh-comlink

    return:
        localiation as a dictionary
    """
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


def gameData(comlink):
    """
        Purpose:
            Retrieve Game Data from swgoh
    
        parameters:
            comlink: swgoh-comlink
    
        return:
            character names dictionary using baseId and nameKey
        """
    characterNames = {}
    today = datetime.now()

    try:
        with open('gameData.json', mode='r') as file:
            gameData = json.load(file)

        fileDate = datetime.strptime(gameData["date"], "%Y-%m-%d")

        daysApart = (today - fileDate).days

    except FileNotFoundError as error:
        open('gameData.json', mode='x')
        daysApart = 8

    if daysApart > 7:
        print(Fore.YELLOW + "Updating Game Data")
        gameData = comlink.get_game_data(request_segment=3, include_pve_units=False)

        units = gameData["units"]

        savedData = {
            "date": today.date().isoformat(),
            "units": units
        }

        with open("gameData.json", mode='w') as file:
            json.dump(savedData, file, indent=2)
        
        print(Fore.GREEN + "Game Data Up To Date")

    else:
        print(Fore.GREEN + "Game Data Up To Date")

    #Update file

    #if up to date

    units = gameData["units"]

    for unit in units:
        id = unit.get("baseId")
        nameKey = unit.get("nameKey")
        if id not in characterNames:
            characterNames[id] = nameKey

    return characterNames


def createCharacterDictionary(localizationData, characterData):
    """
        Purpose:
            Create a dictionary for every character in the game for easy lookup
    
        parameters:
            localizationData: The localization dictionary
            characterData: The character Dictionary
    
        return:
            full character dictionary with the baseId of the character and the readable name
        """
    character_dictionary = {}

    for baseId, nameKey in characterData.items():
        if nameKey in localizationData:
            name = localizationData[nameKey]

            name = name.lower().strip()

            character_dictionary[baseId] = name

    return character_dictionary


def fetchMaterialData(comlink):
    """
        Purpose:
            Retrieve Material Data from swgoh campiagn nodes
    
        parameters:
            comlink: swgoh-comlink
    
        return:
            Material Data in a dictionary
        """
    materialData = {}

    game_data = comlink.get_game_data(request_segment=1, include_pve_units=False)

    materials = game_data["material"]

    for material in materials:
        materialId = material.get("id")
        unitId = material.get("unitDefReference")
        locations = material.get("lookupMission")

        if unitId:
            for location in locations:
                mission = location.get("missionIdentifier")

                campaign_id = mission.get("campaignId")
                map_id = mission.get("campaignMapId")
                node_id = mission.get("campaignNodeId")
                difficulty = mission.get("campaignNodeDifficulty")
                mission_id = mission.get("campaignMissionId")

                #materialData[materialId] = [unitId, campaign_id, map_id, node_id, difficulty, mission_id]

                materialData[materialId] = {"unitId": unitId, "locations": []}
                materialData[materialId]["locations"].append({
                    "campaignId": campaign_id, "mapId": map_id, "nodeId": node_id,
                    "difficulty": difficulty, "missionId": mission_id})

    return materialData


def fetchCampaignData(comlink):
    """
        Purpose:
            Retrieve Campaign Node Data from swgoh
    
        parameters:
            comlink: swgoh-comlink
    
        return:
            campaign data as a dictionary
        """
    campaignData = {}
    
    game_data = comlink.get_game_data(request_segment=4, include_pve_units=False)

    campaigns = game_data["campaign"]

    for campaign in campaigns:
        campaignId = campaign.get("id")
        nameKey = campaign.get("nameKey")
        campaignType = campaign.get("campaignType")

        maps = campaign.get("campaignMap", [])

        for map in maps:
            mapId = map.get("id")
            difficultyGroups = map.get("campaignNodeDifficultyGroup", [])

            for difficultyGroup in difficultyGroups:
                difficulty = difficultyGroup.get("campaignNodeDifficulty")
                nodes = difficultyGroup.get("campaignNode", [])

                for node in nodes:
                    nodeId = node.get("id")
                    nodeNameKey = node.get("nameKey")
                    missions = node.get("campaignNodeMission", [])

                    for mission in missions:
                        missionId = mission.get("id")
                        missionNameKey = mission.get("nameKey")
                        missionShortNameKey = mission.get("shortNameKey")
                        rewards = mission.get("rewardPreview", [])
                        combatType = mission.get("combatType")

                        missionKey = (campaignId, mapId, nodeId, difficulty, missionId)

                        campaignData[missionKey] = {
                             "campaignId": campaignId, "campaignNameKey": nameKey, "campaignType": campaignType,
                             "mapId": mapId, "nodeId": nodeId, "difficulty": difficulty, "missionId": missionId,
                             "nodeNameKey": nodeNameKey, "missionNameKey": missionNameKey, "missionShortNameKey": missionShortNameKey,
                             "rewards": rewards, "combatType": combatType}

    return campaignData


def userRoster(player, characterDict, materialDict, campaignDict):
    """
        Purpose:
            Retrieve the users roster using there player ID (ally code)
    
        parameters:
            player: player id from comlink
            characterDict: Full character dictionary
            materialDict: Full material dictionary
            campaignDict: Full campaign dictionary
    
        return:
            The users full character roster with relevant data
        """
    usersRoster = {}

    for character in player["rosterUnit"]:
        definitionId = character["definitionId"]
        starLevel = character["currentRarity"]
        level = character["currentLevel"]
        gear = character["currentTier"]

        id = definitionId.split(":", 1)[0]

        if id in characterDict:
            name = characterDict[id]

        for materialId, material in materialDict.items():
            unitId = material["unitId"]
            locations = material["locations"]

            unitId = unitId.split(":", 1)[0]

            if unitId == id:
                for location in locations:
                    missionKey = (location["campaignId"], location["mapId"],
                                  location["nodeId"], location["difficulty"], location["missionId"])

                    mission = campaignDict.get(missionKey)

                    if mission:
                        missionLocation = mission["missionShortNameKey"]

                        rewards = mission["rewards"]
                        for reward in rewards:
                            if reward["id"] == materialId:
                                min = reward["minQuantity"]

                                if min == 2:
                                    accelerated = True
                                else:
                                    accelerated = False

                                campaignType = location["campaignId"]

                                if campaignType == 'C01L':
                                    arenaType = 'LightSide'
                                elif campaignType == 'C01D':
                                    arenaType = 'DarkSide'
                                elif campaignType == 'C01SP':
                                    arenaType = 'Fleet'
                                elif campaignType == 'C01C':
                                    arenaType = 'Cantina'
                                else:
                                    arenaType = 'Unknown'

                                usersRoster[id] = [name, starLevel, arenaType, missionLocation, accelerated]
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
        # usersRoster[id] = [name, starLevel, arenaType, missionLocation, accelerated]
        name = units[0]
        starLevel = units[1]
        arenaType = units[2]
        missionLocation = units[3]
        accelerated = units[4]

        if name == choice:
            return [name, starLevel, arenaType, missionLocation, accelerated]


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


def calculateDropRate(unit):
    """
        Purpose:
            Calculate shard drop rate based on character data
    
        parameters:
            unit: chosen unit
    
        return:
            drop rate
    """
    arenaType = unit[2]
    accelerated = unit[4]

    if accelerated == True:
        if arenaType in ['LightSide', 'DarkSide', 'Fleet']:
            dropRate = 3.3
        else:
            dropRate = 6.7
    else: 
        if arenaType in ['LightSide', 'DarkSide', 'Fleet']:
            dropRate = 1.65
        else:
            dropRate = 3.3

    return dropRate


def calculateDaysLeft(dropRate, refreshes, shards):
    """
        Purpose:
            calculate total days to complete farm of character
    
        parameters:
            dropRate: shard drop rate
            refreshes: total refreshes user will use
            shards: total shards the user needs left
    
        return:
            Days left to 7* character
        """
    daysLeft =  shards / (dropRate * (refreshes + 1))

    daysLeft = math.ceil(daysLeft)

    return daysLeft


def main(): 

    init(autoreset=True)

    # ally_code = 737667144

    with SwgohComlink(url="http://localhost:3200") as comlink:
        while True:
            ally_code = input('Enter Ally Code\n> ')

            if ally_code == 'demo':
                    ally_code = 737667144

            try:
                player = comlink.get_player(allycode=ally_code)
                break
            except ValueError as error:
                print(Fore.LIGHTCYAN_EX + "Could not find Ally Code, Please Try Again")

        print(Fore.YELLOW + 'Checking Game Data')
        characterNames = gameData(comlink)
        print(Fore.YELLOW + 'Running localization Data')
        localizationNames = localizationData(comlink)
        print(Fore.YELLOW + 'Fetching Material Data')
        materialData = fetchMaterialData(comlink)
        print(Fore.YELLOW + 'Fetching Campaign Data')
        campaignData = fetchCampaignData(comlink)

    print(Fore.YELLOW + 'Collecting Player Data')
    characterDictionary = createCharacterDictionary(localizationNames, characterNames)
    roster = userRoster(player, characterDictionary, materialData, campaignData)

    print(Fore.GREEN + 'Data Loaded')

    player_name = player.get("name")

    print(f'\nWelcome {player_name}!')

    repeat = ""
    while repeat != 'quit':

        try:
    
            choice = input("\nEnter character Name\n> ").lower().strip()

            chosenUnit = retrieveUnit(roster, choice)

            # chosenUnit[name, starLevel, arenaType, missionLocation, accelerated]
            name = chosenUnit[0].capitalize()
            starLevel = chosenUnit[1]
            arenaType = chosenUnit[2]
            accelerated = chosenUnit[4]

            print(f'\n{name}:\n{starLevel} stars')
            shards = int(input('\nEnter current shard count:  '))
            refreshes = int(input('Enter amount of refreshes used: '))

            shardsLeft = shardsNeeded(starLevel, shards)
            dropRate = calculateDropRate(chosenUnit)
            daysLeft = calculateDaysLeft(dropRate, refreshes, shardsLeft)

            print(f"\nArena Type: {arenaType}\nAccelerated: {accelerated}\n\nDays left to unlock with {refreshes} refreshes: {daysLeft}")

            repeat = input(f"\n[Press any key to continue, or type 'quit' to quit the program]\n> ")

        except TypeError as error:
            print(Fore.LIGHTCYAN_EX + "Character Unit Could Not be Found")
            repeat = input("Did you want to quit?\n(Type 'quit' to quit, press any key to continue)\n> ")
        except ValueError as error:
            print(Fore.LIGHTCYAN_EX + "Please enter a number for shards and refreshes")


if __name__ == "__main__":
    main()
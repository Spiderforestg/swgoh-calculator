from swgoh_comlink import SwgohComlink
import os

# Enter in terminal to activate comlink
# source .venv/bin/activate

# Enter in terminal to start Comlink Server
# sudo docker start swgoh-comlink

ALLY_CODE = 737667144  # Replace with the player's ally code

def clear_screen() -> None:
    os.system("clear" if os.name == "nt" else "clear")

with SwgohComlink(url="http://localhost:3200") as comlink:
    player = comlink.get_player(allycode=ALLY_CODE)

    print("Player name:", player.get("name"))
    print("Guild ID:", player.get("guildId"))
    print("Guild Name:", player.get("guildName"))
    print("Galactic Power:", player.get("galacticPower"))

    print(player.keys())

import json

with open("player_data.json", "w") as file:

    json.dump([], file)
    json.dump(player, file, indent=4)
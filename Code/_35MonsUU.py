import requests
import pandas as pd
import os
import calendar
from Dictionnaries import _35Metas as MD35

#temporary
replay ="https://replay.pokemonshowdown.com/gen9nationaldex35pokes-2679533917"

FOLDER_USAGE = "Usage_Data"

# Created for the weekly meta (1-7 // 8-14 // 15-21)
def week_of_month(d):
    return (d.day - 1) // 7 + 1

# ========================== Showdown Replay ==========================

usage_dic={
    "Poke_name" : [],
    "raw_usage" : [], # Number of time it was present in a team
    "%_usage"   : []
}

# will code this in the future not useful rn
def Add_Remaining_Pokemons(dic, month, year) :
    month_name = calendar.month_name[month]
    return dic


# In  : list of Replay link // month + year to add the Pokemons with 0 usage
# Out : Dict containing the usage data
def Replay_Usage_Extract(replay_lst):

    new_usage_dic={
        "Poke_name" : [],
        "raw_usage" : [],
        "%_usage"   : []
    }
    for replay in replay_lst:
        #opening replay log, trying each known format prefix until one exists
        log = None
        for frmt in REPLAY_FORMATS:
            r = requests.get(f"{frmt}{replay}.log", timeout=10)
            if r.status_code == 200:
                log = r.text
                break
        if log is None:
            print(f"Replay not found: {replay}")
            continue

        #extracting lien containing Pokemon's names
        for ligne in log.splitlines():
            if ligne.startswith("|poke|"):
                p_tab=ligne.split("|")
                clear_p_name=p_tab[3].split(",")[0].strip() #cleaning

                #adding Pokemon raw_usage to the dict to be later converted with pandas
                if clear_p_name not in new_usage_dic["Poke_name"] :
                    new_usage_dic["Poke_name"].append(clear_p_name)
                    new_usage_dic["raw_usage"].append(1)
                else :
                    idx = new_usage_dic["Poke_name"].index(clear_p_name)
                    new_usage_dic["raw_usage"][idx]+=1

    # %_usage convertor
    usage_sum=0
    for i in new_usage_dic["raw_usage"] :
        usage_sum += i
    for p_name in new_usage_dic["Poke_name"] :
        idx2 = new_usage_dic["Poke_name"].index(p_name)
        new_usage_dic["%_usage"].append((new_usage_dic["raw_usage"][idx2]/usage_sum)*100)

    return new_usage_dic


# In  : A usage dict 
# Out : a silly .csv
def Dict_To_csv_Week(u_dic,year,month,week) :
    # creates the folder if missing, does nothing if it exists
    os.makedirs(FOLDER_USAGE, exist_ok=True)  
    
    df = pd.DataFrame(u_dic)
    base = f"usage_{year}_{month}_{week}"
    name = os.path.join(FOLDER_USAGE, f"{base}.csv")

    # Avoid overwrite in case of issue
    version = 2
    while os.path.exists(name):
        name = os.path.join(FOLDER_USAGE, f"{base}_V{version}.csv")
        version += 1
    df.to_csv(name,index=False, encoding="utf-8")
    return


# ============================== Graphic ==============================



# ============================== Discord ==============================

# This is mostly used in case there is a replay that isn't played in showdown 35Pokes like in older metas
# Can be completed with more meta in the future
REPLAY_FORMATS=(
    'https://replay.pokemonshowdown.com/gen9nationaldex35pokes-',
    'https://replay.pokemonshowdown.com/gen9nationaldexag-',
    'https://replay.pokemonshowdown.com/gen9customgame-'
    )

# In  : a discord message posted in the battle archives private_channel
# Out : The string of number after the format in the replay link
def Extract_Link(msg) :
    for frmt in REPLAY_FORMATS :
        for i in range(len(msg)) :
            if msg[i:i+len(frmt)] == frmt : # Check the format
                return msg[i+len(frmt):]


# In : The channel where the command was executed, week/month/year given by the command
# Out : A list containing all replay id fetch during the window
async def Get_Replay_week(replayChannel,week,month,year):
    replay_list=[]
    error_list=[]
    async for i in replayChannel.history(limit=500) :
        if i.created_at.year == year and i.created_at.month == month and week_of_month(i.created_at) == week:
            for frmt in REPLAY_FORMATS :
                if frmt in i.content :
                    replay_list.append(Extract_Link(i.content))
                    break
                else :
                    error_list.append(i.content)

    # Add the unvalid replay to a text file
    with open("replay_error.txt", "w", encoding="utf-8") as r_error:
        r_error.write("\n".join(error_list))

    return replay_list


# print(Replay_Usage_Extract([replay]))
# Dict_To_csv(Replay_Usage_Extract([replay]))
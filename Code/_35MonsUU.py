import requests
import pandas as pd
import discord
from discord.ext import commands
from discord import app_commands


#temporary
replay ="https://replay.pokemonshowdown.com/gen9nationaldex35pokes-2679533917"

usage_dic={
    "Poke_name" : [],
    "raw_usage" : [], # Number of time it was present in a team
    "%_usage"   : []
}


# In  : list of Replay link
# Out : Dict containing the usage data
def replay_usage_extract(replay_lst):

    new_usage_dic=usage_dic
    for replay in replay_lst:
        #opening replay log
        r = requests.get(f"{replay}.log")
        r.raise_for_status()

        #extracting lien containing Pokemon's names
        for ligne in r.text.splitlines():
            if ligne.startswith("|poke|"):
                p_tab=ligne.split("|")
                clear_p_name=p_tab[3].split(",")[0].strip() #cleaning

                #adding Pokemon raw_usage to the dict to be later converted with pandas
                if clear_p_name not in usage_dic["Poke_name"] :
                    new_usage_dic["Poke_name"].append(clear_p_name)
                    new_usage_dic["raw_usage"].append(1)
                else :
                    idx = new_usage_dic["Poke_name"].index(clear_p_name)
                    new_usage_dic["raw_usage"][idx]+=1

    # adding the usage in %
    usage_sum=0
    for i in new_usage_dic["raw_usage"] :
        usage_sum += i

    for p_name in new_usage_dic["Poke_name"] :
        idx2 = new_usage_dic["Poke_name"].index(p_name)
        new_usage_dic["%_usage"].append(new_usage_dic["raw_usage"][idx2]/usage_sum)

    return new_usage_dic

def dict_to_csv(u_dic) :
    return


print(replay_usage_extract([replay]))
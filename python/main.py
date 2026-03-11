# “Based on 2025 performance data, which available driver would maximise expected points for a mid‑field F1 team over the next two seasons?”

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

YEAR = 2025

DRIVER_C = {1:"#FF0000",4:"#2E8B57",807:"#00FF00",830:"#0000B0",832:"#007FFE",839:"#191919",840:"#2E8B57",842:"#FF69B4",844:"#FF0000",846:"#FE7F00",847:"#00CACA",848:"#007FFE",852:"#0000B0",857:"#FE7F00",859:"#7B68EE",860:"#191919",861:"#FF69B4",862:"#FF69B4",863:"#00CACA",864:"#00FF00",865:"#7B68EE"}
TEAM_C = {1:"#FE7F00",3:"#007FFE",6:"#FF0000",9:"#0000B0",15:"#00FF00",117:"#2E8B57",131:"#00CACA",210:"#191919",214:"#FF69B4",215:"#7B68EE"}

drivers = pd.read_csv("./db/drivers.csv")
qualifyinglaps = pd.read_csv("./db/qualifying.csv")
constructors = pd.read_csv("./db/constructors.csv")
constructors_standings = pd.read_csv("./db/constructor_standings.csv")
lap_times = pd.read_csv("./db/lap_times.csv")
circuits = pd.read_csv("./db/circuits.csv")
races = pd.read_csv("./db/races.csv")

drivers = drivers.dropna(subset=["driverId"])
# drivers = drivers.to_numpy()
# print(lap_times)
races_2025 = races.loc[races["year"] == YEAR, ["raceId", "name"]]
# print(races_2025[["raceId", "name"]])

lap_merge = lap_times.merge(
    races_2025,
    on='raceId',
    how="inner"
)
circuits_2025 = lap_merge[["raceId", "name"]].drop_duplicates().values
# print(circuits_2025)

drivers["driver_name"] = drivers["forename"] + " " + drivers["surname"]
laps_finalver = lap_merge.merge(
    drivers[["driverId", "driver_name"]],
    on="driverId",
    how="left"
) 
# 2025 F1 Drivers
drivers_2025 = laps_finalver[["driverId", "driver_name"]].drop_duplicates()

# Constructor Standings
r = races_2025.merge(
    constructors_standings[["raceId", "constructorId", "position", "wins", "points"]],
    on='raceId',
    how="left"
)

temp = constructors.rename(columns={"name": "team_name"})

r = r.merge(
temp[["constructorId", "team_name"]],
on="constructorId",
how="left"
)

r = r.rename(columns={"name": "track_name"})

laps_finalver = laps_finalver.rename(columns={"name": "track_name"})
laps_reorder = laps_finalver[['raceId', 'track_name', 'driverId', 'driver_name', 'lap', 'position', 'time', 'milliseconds']]
# print(laps_reorder)

def getAllLapsByDriver(raceId):
    filter_driver_laps = laps_reorder[(laps_reorder["raceId"] == raceId)]
    return filter_driver_laps if not filter_driver_laps.empty else None 

def getFastestLap(raceId, driverId):
    filter_driver_laps = laps_reorder[(laps_reorder["driverId"] == driverId) & (laps_reorder["raceId"] == raceId)]
    fastest = filter_driver_laps["milliseconds"].min()
    fastest_driver_lap = filter_driver_laps[filter_driver_laps["milliseconds"] == fastest]
    # print(fastest_driver_lap[["lap", "position", "time", "milliseconds", "track_name", "driver_name"]].values)

    # return fastest_driver_lap[["lap", "position", "time", "milliseconds", "track_name", "driver_name"]].values
    # print(fastest_driver_lap[["driver_name", "milliseconds"]].values)
    return int(fastest_driver_lap["milliseconds"].values[0]) if not fastest_driver_lap.empty else None


# def getMostLapsInTrack(raceId, driverId = None):
#     most_laps = None
#     if driverId is not None:
#         most_laps = laps_reorder[(laps_reorder["driverId"] == driverId) & (laps_reorder["raceId"] == raceId)]
      
#     # print(most_laps)
#     return most_laps

def getDriverTotalLaps(driverId = None):
    laps_per_driver = None

    if driverId is not None:
        laps_per_driver = laps_reorder[laps_reorder["driverId"] == driverId]
        laps_per_driver = laps_per_driver.groupby("driver_name").size().reset_index(name="total_laps")
    else:
        laps_per_driver = laps_reorder.groupby("driver_name").size().reset_index(name="total_laps")

    laps_per_driver = laps_per_driver.sort_values("total_laps", ascending=False)

    return laps_per_driver

def gteFastestLapsByDrivers(raceId):
    array = []
    for driverId, driver_name in drivers_2025.values:
        fastest_lap = getFastestLap(raceId, driverId)
        if fastest_lap == None:
            continue
        array.append({driver_name: fastest_lap})

    return array

def getAllLapsByCircuit(raceId) -> list: 
    result = []
    for lap, milliseconds in laps_reorder[["lap", "milliseconds"]]:
        getDriveLaps = getAllLapsByDriver(raceId)
        if getDriveLaps == None:
            continue
        result.append(milliseconds/1000)
    return result

def getTrackNameById(raceId):
    for rId, track_name in races_2025.values:
        if rId == raceId:
            return track_name
        

def getConstructorStandingsById(raceId):
    global r
    r = r[r["raceId"] == raceId]
    return r

def getConstructorStandingsGapById(raceId1, raceId2):

    r1 = r[r["raceId"] == raceId1]
    r2 = r[r["raceId"] == raceId2]
    return r1, r2
        
# def equalDataLen(a, b):
#     len_a = len(a)
#     len_b = len(b)

#     if len_a < len_b:
#         for i in driver_names[a:]:
#             a.update()

if __name__ == "__main__":

    TRACKID = 1145
    offset = 5
    result = gteFastestLapsByDrivers(TRACKID)
    flatten = {k: v/1000 for d in result for k, v in d.items()}
    colors = [DRIVER_C[d] for d in drivers_2025["driverId"]]
    teams_colors = [TEAM_C[d] for d in r["constructorId"]]
    driver_names = drivers_2025["driver_name"].dropna().values

    # print(circuits_2025)

    length_flatten = len(flatten)
    length_driver_names = len(drivers_2025)
    if length_flatten < length_driver_names:
        for i in driver_names[length_flatten:]:
            flatten.update({i: None})

    # Bar Chart, get the minimum time set by driver
    # df = pd.DataFrame({"Driver": driver_names, "Seconds": list(flatten.values())})
    # # df = df.reset_index().rename(columns={"index": "Driver"})

    # chart_title = getTrackNameById(TRACKID)
    # ax = df.plot(title=chart_title+" (Lowest is the best)", x="Driver", y="Seconds", kind="bar", color=colors, legend=False, figsize=(10, 7))

    # handles = ax.patches
    # labels = df["Driver"].tolist()
    # ax.legend(handles, labels, title="Driver", bbox_to_anchor=(1, 1), loc="upper left")

    # x_min, x_max = 0, len(driver_names)
    # y_min, y_max = laps_reorder["milliseconds"].min(), laps_reorder["milliseconds"].max()

    # ax.set_xlim(x_min-.8, x_max)
    # # ax.set_ylim(y_min, y_max+offset)
    # plt.tight_layout()
    # plt.show()

    # Constructors Standings
    result = getConstructorStandingsById(1147)
    df = pd.DataFrame({"Teams": result["team_name"], "Points": result["points"]})
    track_n = result["track_name"].reset_index()["track_name"].values[0]
    ax = df.plot(title="Midfield Constructor Points after "+track_n, x="Teams", y="Points", kind="bar", color=teams_colors, legend=False, figsize=(10, 7))
    handles = ax.patches
    labels = df["Teams"].tolist()
    ax.legend(handles, labels, title="Teams", bbox_to_anchor=(1, 1), loc="upper left")
    plt.ylabel("Points")
    plt.tight_layout()
    plt.show()

    #Constructors Gap
    result1, result2 = getConstructorStandingsGapById(1154, 1155)
    result1t = result1["points"].reset_index(drop=True)
    result2t = result2["points"].reset_index(drop=True)
    result_points = result2t - result1t
    df = pd.DataFrame({"Teams": result1["team_name"].values, "Points": result_points})
    df = df.sort_values("Points", ascending=False)
    #setting colors
    print(r["constructorId"].map(TEAM_C))
    df["Color"] = r["constructorId"].map(TEAM_C)
    print(df)

    track_n1 = result1["track_name"].reset_index()["track_name"].values[0]
    track_n2 = result2["track_name"].reset_index()["track_name"].values[0]

    ax = df.plot(title="Midfield Constructor Points Gap between "+track_n1+" and "+track_n2, x="Teams", y="Points", kind="bar", color=df["Color"], legend=False, figsize=(10, 7))
    handles = ax.patches
    labels = df["Teams"].tolist()
    ax.legend(handles, labels, title="Teams", bbox_to_anchor=(1, 1), loc="upper left")
    plt.ylabel("Points")
    plt.tight_layout()
    plt.show()

    # data = pd.DataFrame(r)
    # data= data.sort_values("raceId")
    # plot = data.pivot_table(index="track_name", columns="team_name", values="points", aggfunc="sum", sort=False)
    # ax = plot.plot(kind="line", marker="o", figsize=(12, 6), color=teams_colors)
    # ax.set_xticks(range(len(plot.index)))
    # ax.set_xticklabels(plot.index, rotation=45, ha='right')

    # plt.title("Team points per race", fontsize=13)
    # plt.ylabel("Points")
    # plt.xlabel("Track Name")
    # plt.grid(True, linestyle="--", alpha=0.7)
    # plt.legend(title="Teams", bbox_to_anchor=(1.0, 1), loc="upper left")
    # plt.tight_layout()

    # plt.show()


    # F1 Team points difference
    

    #Scatter Diagram (Drivers race pace)
    TRACK_ID = 1151 # 1151 = Emilia Romagna, Imola GP
    offset = 5
    result = getAllLapsByDriver(TRACK_ID)
    # print(result)

    result["milliseconds"] = result["milliseconds"] / 1000
    result.rename(columns={"milliseconds": "Seconds"}, inplace=True)
    lap = result["lap"]
    seconds = result["Seconds"]
    x_min, x_max = lap.min(), lap.max()
    y_min, y_max = seconds.min(), seconds.max()

    df = pd.DataFrame({ "Number of Laps": lap, "Seconds": seconds })

    mean = result["Seconds"].mean()
    median = result["Seconds"].median()
    mode = result["Seconds"].mode()[0]

    std = df.std()
    ci_margin = 1.96 * (std / np.sqrt(len(result)))

    chart_title = getTrackNameById(TRACK_ID)
    ax = df.plot(title="["+chart_title+"] Driver Lap Times (Lowest is the best)", x="Number of Laps", y="Seconds", kind="scatter", legend=False, c="Black", figsize=(10, 6))

    lower_bound = mean-std
    upper_bound = mean+std
    lower_bound = lower_bound["Seconds"]
    upper_bound = upper_bound["Seconds"]

    lower_bound_ci = (mean - ci_margin)["Seconds"]
    upper_bound_ci = (mean + ci_margin)["Seconds"]
    #margin of error

    ax.axhline(mean, color="blue", linestyle="--", label=f"Mean = {mean:.2f}")
    ax.axhline(median,color="yellow", linestyle="--", label=f"Median = {median:.2f}")
    ax.axhline(mode, color="purple", linestyle="--", label=f"Mode = {mode:.2f}")
    ax.axhspan(lower_bound, upper_bound, color='yellow', alpha=0.2, label='±1 Standard Deviation')
    ax.axhspan(lower_bound_ci, upper_bound_ci, color='red', alpha=0.4, label='95% Confidence Interval')
    ax.set_xlim(0, x_max+offset/2)
    ax.set_ylim(y_min, y_max+offset)

    plt.tight_layout()
    plt.legend()
    plt.show()



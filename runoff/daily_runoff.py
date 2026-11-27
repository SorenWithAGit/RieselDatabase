import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from src import calculations as cal
from src import weatherhydrology as wt

output_folder = r"I:\programming\runoff\scatter_plots\runoff_comparison\by_date"

sites = ["SW12", "SW17", "W1", "W6", "W10", "W12", "W13", "Y2", "Y6", "Y8", "Y10", "Y13", "Y14"]
daily_ro = []
web_daily = []
comparison = []

for site in sites:
      ro = pd.read_excel(r"I:\programming\runoff\daily\daily_s_l_runoff.xlsx", sheet_name = site)
      ro = ro.rename(columns = {"timestamp" : "date"})
      daily_web_ro = pd.read_excel(r"I:\programming\runoff\daily\daren_runoff_2006-2019.xlsx", sheet_name = site)
      daily_ro.append(ro)
      web_daily.append(daily_web_ro)
      merged_dat = pd.merge(
            ro[["site", "date", "s runoff (in)"]],
            daily_web_ro[["site", "date", "runoff (in)"]],
            on = ["site", "date"],
            how = "inner"
      )
      filtered_merge = merged_dat[(merged_dat["s runoff (in)"] != 0) & (merged_dat["runoff (in)"] != 0)]
      comparison.append(filtered_merge)




for s, df in enumerate(daily_ro):
    site = sites[s]
    print(sites[s])
    # print(df)
    # print(web_daily[s])
    comp = comparison[s]
    comp["s runoff (in)"] = comp["s runoff (in)"].round(4)
    ratio = comp["s runoff (in)"] / comp["runoff (in)"]
    comp["s ro / ro"] = ratio
    comp["s ro / ro"] = comp["s ro / ro"].round(2)
    comp["ratio s scale"] = (comp["s ro / ro"] - 1) * comp["s runoff (in)"]
    comp["ratio s scale"] = comp["ratio s scale"].round(2)
    comp["ratio ro scale"] = (comp["s ro / ro"] - 1) * comp["runoff (in)"]
    comp["ratio ro scale"] = comp["ratio ro scale"].round(2)
    comp[">0.95 & <1.05"] = ratio.where(ratio.between(0.95, 1.05)).round(2)
    comp["<0.95"] = ratio.where(ratio < 0.95).round(2)
    comp[">1.05"] = ratio.where(ratio > 1.05).round(2)
    print(comp)


    # dates = pd.to_datetime(comp["date"])
    # s_q = comp["s runoff (in)"]
    # q = comp["runoff (in)"]
    # plt.figure(figsize=(10, 6))

    # plt.scatter(dates, q, color='red', alpha=0.6, edgecolors='none', 
    #     label='runoff (in)')

    # plt.scatter(dates, s_q, color='blue', alpha=0.6, edgecolors='none', 
    #     label='s runoff (in)')

    # plt.title(f"Daily Runoff Comparison - Site {site}", fontsize=14, pad=15)
    # plt.xlabel("Date", fontsize=11)
    # plt.ylabel("Runoff (in)", fontsize=11)
    # plt.legend(loc='upper left', frameon=True)
    # plt.grid(True, linestyle='--', alpha=0.5)
    # plt.tight_layout()

    # if output_folder:
    #     os.makedirs(output_folder, exist_ok=True)
    #     save_path = os.path.join(output_folder, f"{site}_daily_comparison.png")
    #     plt.savefig(save_path, dpi=300)
    #     print(f"Saved visualization matrix to: {save_path}")
    #     plt.close() # Instantly frees memory blocks
    
    # else:
    #     plt.show()

with pd.ExcelWriter(r"I:\programming\runoff\daily\daily_runoff_comparison2.xlsx") as writer:
    for i, ro in enumerate(comparison):
        dataframe = ro
        dataframe.to_excel(writer, sheet_name = sites[i], index = False)

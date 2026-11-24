import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VACLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import pandas as pd
import numpy as np
from src import weatherhydrology as wth
from src import calculations as cal
import time
from multiprocessing import Pool



if __name__ == "__main__":
    start = time.perf_counter()

    auto_ro = wth.automation
    plts = wth.create_plots
    c_ro = cal.runoff_calculator()

    # sites = ["SW12"]
    sites = ["SW12", "SW17", "W1", "W6", "W10", "W12", "W13", "Y2", "Y6", "Y8", "Y10", "Y13", "Y14"]
    l_sites = ["W1", "W6", "W10", "Y2", "Y6", "Y8", "Y10"]

### Read raw data, perform calculations, read reported data, merge

    with Pool() as pool:
      raw_root_folder = r"I:\programming\runoff\raw_logger_files\\{site}"
      report_root_folder = r"I:\programming\runoff\daren_reported_runoff\\{site}"

### automate comparison with Pool

    #   comparison_args = raw_args = [(site, raw_root_folder, report_root_folder) for site in sites]
    #   comparison_results = pool.starmap(auto_ro.automate_runoff_comparison, comparison_args)

### automate runoff calculations with Pool

      runoff_args = [(site, raw_root_folder) for site in sites]
      runoff_results = pool.starmap(auto_ro.automate_runoff, runoff_args)


    comparisons = {site: [] for site in sites}

    runoff = {site: [] for site in sites}

    daily_ro = []

### runoff results for Merilynn

    for site, comparison in zip(sites, runoff_results):
          runoff[site] = comparison

    for site in sites:
        ro_df = runoff[site].copy() 

        ro_df = ro_df.loc[:, ["site", "timestamp", "date", "sampling interval (min)", "s level (ft)",
                            "discharge rate (cfs)",]]

        ro_df["s runoff (mm)"] = c_ro.s_runoff_mm(ro_df["sampling interval (min)"], ro_df["discharge rate (cfs)"], site)
        ro_df["s runoff (in)"] = ro_df["s runoff (mm)"] / 25.4

        ro_df["timestamp"] = pd.to_datetime(ro_df["timestamp"], format = "mixed")
        ro_df = ro_df.set_index("timestamp")
        ro_df.index.name = "timestamp"

        ro_daily_df = (
            ro_df.groupby("site")[["s runoff (mm)", "s runoff (in)"]]
            .resample("D")
            .sum()
            .reset_index()
        )

        ro_daily_df = ro_daily_df.loc[:, ["site", "timestamp", "s runoff (mm)", "s runoff (in)"]]
        ro_daily_df = ro_daily_df.rename(columns = {
            "timestamp" : "date",
            "s runoff (mm)" : "runoff (mm)",
            "s runoff (in)" : "runoff (in)"
        })

        # print(ro_daily_df)
        
        full_year = pd.date_range(start = "2020-01-01", end = "2025-12-31", freq = "D")

        daily_2020_2025 = ro_daily_df[ro_daily_df["date"].between("2020-01-01", "2025-12-31")]
        daily_2020_2025 = (
            daily_2020_2025.set_index('date')
            .reindex(full_year)
            .rename_axis('date')
            .reset_index()
            .assign(site = site)
        )
        print(daily_2020_2025)
        daily_ro.append(daily_2020_2025)


### export Merilynn daily values to excel one wier per sheet
       
    # with pd.ExcelWriter(r"I:\programming\runoff\runoff_2020-2025.xlsx") as writer:
    #   for i, ro in enumerate(daily_ro):
    #       dataframe = ro
    #       dataframe.to_excel(writer, sheet_name = sites[i], index = False)



### Comparison filters & plots

    # for site, comparison in zip(sites, comparison_results):
    #   comparisons[site] = comparison

      # if site not in l_sites:
      #   print(f"--- Filtered Data for Site with no l Q: {site} ---")
      #   print(comparisons[site]["sampling interval (min)"].unique())
      #   print(comparisons[site])

      # elif site in l_sites:
      #     print(f"--- Filtered Data for Site with matching l Q: {site} ---")
      #   #   comparisons[site] = auto_ro.automate_l_q_check(comparisons[site])
      #     print(comparisons[site]["sampling interval (min)"].unique())
      #     print(comparisons[site])


        #   total_runoff_df = comparisons[site].groupby("date")

          # summary_s_q_df = comparisons[site].groupby("date")["raw s discharge rate (cfs)"].agg(
          #   first_s_discharge="first",
          #   last_s_discharge="last"
          #   )
        #   print(f"--- First & last s Q: {site} ---")
        #   summary_s_q_df = summary_s_q_df[(summary_s_q_df["first_s_discharge"] != float(0)) | (summary_s_q_df["last_s_discharge"] != float(0))]
        #   print(summary_s_q_df)

          # summary_l_q_df = comparisons[site].groupby("date")["raw l discharge rate (cfs)"].agg(
          #   first_l_discharge="first",
          #   last_l_discharge="last"
          #   )
        #   print(f"--- First & last l Q: {site} ---")
        #   summary_l_q_df = summary_l_q_df[(summary_l_q_df["first_l_discharge"] != float(0)) | (summary_l_q_df["last_l_discharge"] != float(0))]
        #   print(summary_l_q_df)

        #   output = r"I:\programming\runoff\scatter_plots\daren_l_Q"
        #   plts.runoff_comparison(site, comparisons[site], output)


        #   save_path = r"I:\programming\runoff\box_plots\daren_l_Q"
        #   plts.first_last_s_box(site, summary_s_q_df, save_path)

        #   save_path = r"I:\programming\runoff\scatter_plots\daren_l_Q"
        #   plts.first_last_l_q_scatter(site, summary_l_q_df, save_path)
        #   plts.first_last_s_q_scatter(site, summary_s_q_df, save_path)

        #   save_path = r"I:\programming\runoff\box_plots\daren_l_Q"
        #   plts.first_last_q_box(site, summary_l_q_df, save_path)

### Daily Runoff

    # for site, comparison in zip(sites, comparison_results):
    #       # comparisons[site] = comparison
    #       ro_df = comparisons[site].copy()
    #       ro_df = ro_df.loc[:, ["site", "timestamp", "date", "sampling interval (min)", "raw s level (ft)", "raw l level (ft)",
    #                           "raw_index", "raw_file_name", "raw_line_num",
    #                           "raw s discharge rate (cfs)", "raw l discharge rate (cfs)"]]

    #       ro_df["s runoff (mm)"] = c_ro.s_runoff_mm(ro_df["sampling interval (min)"], ro_df["raw s discharge rate (cfs)"], site)
    #       ro_df["s runoff (in)"] = ro_df["s runoff (mm)"] / 25.4
    #       ro_df["l runoff (mm)"] = c_ro.l_runoff_mm(ro_df["sampling interval (min)"], ro_df["raw l discharge rate (cfs)"], site)
    #       ro_df["l runoff (in)"] = ro_df["l runoff (mm)"] / 25.4

    #       ro_df["timestamp"] = pd.to_datetime(ro_df["timestamp"], format = "mixed")
    #       ro_df = ro_df.set_index("timestamp")
    #       ro_df.index.name = "timestamp"

    #       ro_daily_df = (
    #          ro_df.groupby("site")[["s runoff (mm)", "s runoff (in)", "l runoff (mm)", "l runoff (in)"]]
    #          .resample("D")
    #          .sum()
    #          .reset_index()
    #       )

    #       daily_ro.append(ro_daily_df)

          # print(site)
          # print(ro_daily_df)

          # if site == "SW12":
          #    desired_date = comparisons[site][
          #    (comparisons[site]["date"] == "2016-4-17") & \
          #     (comparisons[site]["daren flow (cfs)"].astype(float) != comparisons[site]["raw s discharge rate (cfs)"]).astype(float)]
          #    print("SW12: 4/17/2016")
          #    print(desired_date)

  ### Count all level range parameters

    # lvl_checks = {
    #     "SW12": [0.3, 0.6, 1.1, 2.99, 2.99],
    #     "SW17": [0.3, 0.6, 1.5, 1.5],
    #     "W1":   [0.399, 0.699, 0.699],
    #     "W6":   [0.219, 0.219],
    #     "W10":  [0.219, 0.219],
    #     "W12":  [0.1, 0.5, 0.5],
    #     "W13":  [0.1, 0.5, 0.5],
    #     "Y2":   [0.65, 0.9, 0.9],
    #     "Y6":   [0.249, 0.499, 0.499],
    #     "Y8":   [0.219, 0.219],
    #     "Y10":  [0.219, 0.219],
    #     "Y13":  [0.2, 0.6, 0.6],
    #     "Y14":  [0.6, 0.6]
    # }

    # for site in sites:
    #     print(f"--- {site} ---")
        
    #     # Deduplicate columns once per site
    #     df = comparisons[site].loc[:, ~comparisons[site].columns.duplicated()]
        
    #     # Force "raw s level (ft)" to a single 1D Series (handles MultiIndex/sub-columns)
    #     level_col = df["raw s level (ft)"]
    #     if isinstance(level_col, pd.DataFrame):
    #         level_col = level_col.iloc[:, 0]
            
    #     # Create sorted unique thresholds with -inf and +inf outer bounds
    #     unique_thresholds = sorted(set(lvl_checks[site]))
    #     bins = [-np.inf] + unique_thresholds + [np.inf]
        
    #     # 1. Count values in every bracket without double-counting endpoints [low, high)
    #     for low, high in zip(bins, bins[1:]):
    #         count = level_col.between(low, high, inclusive="left").sum()
    #         print(f"  Range [{low}, {high}): {count} values")
            
    #     # 2. Check l_sites and print flow comparison stats
    #     if site not in l_sites:
    #         print(f"{site} No l well")
    #     else:
    #         flow1 = df["daren flow (cfs)"].iloc[:, 0] if isinstance(df["daren flow (cfs)"], pd.DataFrame) else df["daren flow (cfs)"]
    #         flow2 = df["raw l discharge rate (cfs)"].iloc[:, 0] if isinstance(df["raw l discharge rate (cfs)"], pd.DataFrame) else df["raw l discharge rate (cfs)"]
            
    #         total = (flow1.astype(float) < 0.1).sum()
    #         l_q_count = (flow1.astype(float) == flow2.astype(float)).sum()
    #         percent = (l_q_count / total) * 100
    #         print(f"{site} # of l well calculations: {l_q_count} out of {total}, {percent:.2f}%")

### Print Individual Wiers and Dates
    # wier = "SW12"
    # target_dates = ["2007-1-13", "2007-3-13", "2007-5-1", "2007-5-2", "2007-5-26", "2007-5-27", "2007-7-13",
    #                 "2009-10-26",
    #                 "2012-3-20",
    #                 "2013-10-26",
    #                 "2016-3-9",
    #                 "2019-4-24", "2019-5-2", "2019-5-8"]
    
    # df = comparisons[wier].loc[:, ~comparisons[wier].columns.duplicated()]
    # for d in target_dates:
    #   filtered = df[
    #       (df["date"] == d) & 
    #       (df["daren flow (cfs)"].astype(float) != df["raw s discharge rate (cfs)"].astype(float))
    #   ]
    #   print(d)
    #   print(filtered)



### export daily values to excel one wier per sheet
       
    # with pd.ExcelWriter(r"I:\programming\runoff\raw_logger_files\daily_s_l_runoff.xlsx") as writer:
    #   for i, ro in enumerate(daily_ro):
    #       dataframe = ro
    #       dataframe.to_excel(writer, sheet_name = sites[i], index = False)


### merge comparisons, not needed?


#          merged_dat = merges[site]
#          report_dat = reported_flows[site]
#          total_merged = len(merged_dat)
#          flow = merged_dat["daren flow (cfs)"].astype(float)
#          discharge = merged_dat["raw s discharge rate (cfs)"].astype(float)
#          l_discharge = merged_dat["raw l discharge rate (cfs)"].astype(float)
#          is_consistent = (np.isclose(flow, discharge, rtol = 0.0005)) | (np.isclose(flow, l_discharge, rtol = 0.0005))
#          match_count = is_consistent.sum()
#          incosistent_count = (~is_consistent).sum()
#          num_entries = len(report_dat["date"])
#          not_matches = num_entries - total_merged

#         #  print(merged_dat)
#         #  print("\n")
#         #  print("\n")

#          inconsistent_records = merged_dat[~is_consistent].copy()
#          inconsistent_records["daren flow (cfs)"] = pd.to_numeric(inconsistent_records["daren flow (cfs)"], errors='coerce')

#          c = cal.runoff_calculator()
#          inconsistent_records["daren s level (ft)"] = c.calculate_level(inconsistent_records["daren flow (cfs)"], site)[0].copy()
#          inconsistent_records["daren l level (ft)"] = c.calculate_level(inconsistent_records["daren flow (cfs)"], site)[1].copy()
#         #  inconsistent_records = inconsistent_records.iloc[:,[0,1,2,3,4,5,13,14,6,7,8,9,10,11,12]]
#          inconsistent_records = inconsistent_records.loc[:,["report_index", "daren_file_name", "daren_line_num", "site", "date",
#                                                             "time (min)", "daren s level (ft)", "daren l level (ft)", "daren flow (cfs)", "raw_file_name",
#                                                             "raw_line_num", "raw s level (ft)", "raw l level (ft)", "raw s discharge rate (cfs)", 
#                                                             "raw l discharge rate (cfs)"]]
#          print(inconsistent_records)

#          inconsistent_export = r"I:\programming\runoff\mismatched_data"

#         #  file_path = os.path.join(inconsistent_export, site + "_mismatched.csv")
#         #  inconsistent_records.to_csv(file_path, index = False)
#         #  print(f"Saved: {file_path}")

#          missing_records = report_dat[~report_dat.index.isin(merged_dat["report_index"])].copy()

#         #  print(missing_records)

#         #  missing_records["flow (cfs)"] = pd.to_numeric(missing_records["flow (cfs)"], errors='coerce')
#         #  missing_records["flow (in/hr)"] = pd.to_numeric(missing_records["flow (in/hr)"], errors='coerce')


#          missing_target_cols = ["flow (cfs)", "flow (in/hr)"]
#          m_cols = [col for col in target_cols if col in missing_records.columns]
#          # Convert all target columns to floats, converting text/errors to NaN
#         #  missing_records[m_cols] = missing_records[m_cols].apply(pd.to_numeric, errors='coerce')
#          missing_records[m_cols] = missing_records[m_cols].astype(float)
#          is_zero = missing_records["flow (cfs)"] == float(0)
#          zero_count = is_zero.sum()
         

#          # Keep rows where AT LEAST ONE column is not effectively zero and not missing
#          filtered_missing = missing_records[(missing_records[m_cols].abs() > 1e-5).any(axis=1)] 
#          # Strip down the filter to just the flow column
#          missing_records["flow (cfs)"] = pd.to_numeric(missing_records["flow (cfs)"], errors='coerce')
#          missing_records["time (min)"] = pd.to_numeric(missing_records["time (min)"], errors='coerce')
#          filtered_missing = missing_records[((missing_records["flow (cfs)"].abs() > 1e-5) & (missing_records["time (min)"] != 1440))]




#          print(f"{site} number of published entries: {num_entries}")
#          print(site + f" number of mismatched entries: {not_matches:,}")
#          print(site + f" number of mismatched entries == 0: {zero_count:,}")
#          print(f"{site} % Dates Matched: {total_merged / num_entries * 100:,.2f}%")
#          print(site + f" Total overlapping date/time entries: {total_merged:,}")
#          print(site + f" Consistent values (flow matches s or l): {match_count:,}")
#          print(site + f" Inconsistent values (Mismatches):     {incosistent_count:,}")
#          print(f"{site} % Inconsistent Values (Mismatches): {incosistent_count / total_merged * 100:,.2f}%")
#          print("\n")
#          print("\n")


        #  print(filtered_missing)
        #  print("\n")
        #  print("\n")
    
    raw_export_dir = r"I:\programming\runoff\raw_logger_files"

    # for key, df in flows.items():
    #     file_path = os.path.join(raw_export_dir, f"{key}_filtered.csv")
    #     df.to_csv(file_path, index = False)
    #     print(f"Saved: {file_path}")


    finish = time.perf_counter()
    total_seconds = finish - start
    mins, secs = divmod(total_seconds, 60)
    print(f'Finished in {int(mins)} minute(s) and {round(secs)} second(s)')









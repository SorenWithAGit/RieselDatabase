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

    with Pool() as pool:
      raw_root_folder = r"I:\programming\runoff\raw_logger_files\\{site}"
      report_root_folder = r"I:\programming\runoff\daren_reported_runoff\\{site}"

      comparison_args = raw_args = [(site, raw_root_folder, report_root_folder) for site in sites]
      comparison_results = pool.starmap(auto_ro.automate_runoff_comparison, comparison_args)

    comparisons = {site: [] for site in sites}

    daily_ro = []


    for site, comparison in zip(sites, comparison_results):
      comparisons[site] = comparison

      if site not in l_sites:
        print(f"--- Filtered Data for Site with no l Q: {site} ---")
        print(comparisons[site]["sampling interval (min)"].unique())
        print(comparisons[site])

      elif site in l_sites:
          print(f"--- Filtered Data for Site with matching l Q: {site} ---")
        #   comparisons[site] = auto_ro.automate_l_q_check(comparisons[site])
          print(comparisons[site]["sampling interval (min)"].unique())
          print(comparisons[site])


        #   total_runoff_df = comparisons[site].groupby("date")

          summary_s_q_df = comparisons[site].groupby("date")["raw s discharge rate (cfs)"].agg(
            first_s_discharge="first",
            last_s_discharge="last"
            )
        #   print(f"--- First & last s Q: {site} ---")
        #   summary_s_q_df = summary_s_q_df[(summary_s_q_df["first_s_discharge"] != float(0)) | (summary_s_q_df["last_s_discharge"] != float(0))]
        #   print(summary_s_q_df)

          summary_l_q_df = comparisons[site].groupby("date")["raw l discharge rate (cfs)"].agg(
            first_l_discharge="first",
            last_l_discharge="last"
            )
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

    for site, comparison in zip(sites, comparison_results):
          comparisons[site] = comparison
          ro_df = comparisons[site].copy()
          ro_df = ro_df.loc[:, ["site", "timestamp", "date", "sampling interval (min)", "raw s level (ft)", "raw l level (ft)",
                              "raw_index", "raw_file_name", "raw_line_num",
                              "raw s discharge rate (cfs)", "raw l discharge rate (cfs)"]]

          ro_df["s runoff (mm)"] = c_ro.s_runoff_mm(ro_df["sampling interval (min)"], ro_df["raw s discharge rate (cfs)"], site)
          ro_df["s runoff (in)"] = ro_df["s runoff (mm)"] / 25.4
          ro_df["l runoff (mm)"] = c_ro.l_runoff_mm(ro_df["sampling interval (min)"], ro_df["raw l discharge rate (cfs)"], site)
          ro_df["l runoff (in)"] = ro_df["l runoff (mm)"] / 25.4

          ro_df["timestamp"] = pd.to_datetime(ro_df["timestamp"], format = "mixed")
          ro_df = ro_df.set_index("timestamp")
          ro_df.index.name = "timestamp"

          ro_daily = (
             ro_df.groupby("site")[["s runoff (mm)", "s runoff (in)", "l runoff (mm)", "l runoff (in)"]]
             .resample("D")
             .sum()
             .reset_index()
          )

          daily_ro.append(ro_daily)

          print(site)
          print(ro_daily)

       
    # with pd.ExcelWriter(r"I:\programming\runoff\raw_logger_files\daily_s_l_runoff.xlsx") as writer:
    #   for i, ro in enumerate(daily_ro):
    #       dataframe = ro
    #       dataframe.to_excel(writer, sheet_name = sites[i], index = False)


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









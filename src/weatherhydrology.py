import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VACLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from src import calculations as cal
import glob
import time
from multiprocessing import Pool
from functools import partial
from pathlib import Path
import math
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import MultipleLocator
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from datetime import datetime, timedelta


class files:
    
    # collect list of file paths and file names from root folders
    def get_files(root_folder: "str", file_identifier: "str"):
        # Collect file paths and file names
        file_paths = glob.glob(root_folder + "//" + file_identifier)
        files = []
        for path in file_paths:
            file = os.path.basename(path).split("/")[-1]
            files.append(file)
        return file_paths, files


class weather:

    def read_excel(filepath: "str"):
            # define headers
            headers = ["mo", "day", "year", "Max Temp (C)", "Min Temp (C)", "Precip (mm)"]
            # read excel data into pandas dataframe and drop original labels
            df = pd.read_excel(filepath)
            df = df.drop(index = [0, 1, 2, 3])
            # collect labels to rename columns
            df_columns = df.columns.tolist()
            column_dict = dict(zip(df_columns, headers))
            # rename columns with proper headers
            df = df.rename(columns = column_dict)
            df = df.reset_index(drop = True)
            return df

    def read_hr_txt(filepath: "str"):
        rows = []
        with open(filepath, "r") as file:
            for line in file:
                rows.append(line.split())
        
        avg_rows = [sublist for sublist in rows if sublist]

        # for i, label in enumerate(column_labels):
        #     print("row " + str(i) + " with len: " + str(len(label)))
        #     print(label)

                # Units for Columns
        # TGAD, average air temp, units deg C
        # TMAX, air temp max, units deg C
        # TMIN, air temp min, units deg C
        # RHMXD, relative humidity max daily, units %
        # RHMUD, relative humidity min daily, units %
        # VPRSD, vapor pressure average daily, units kPa
        # SRAD, solar radiation, units MJ/m2 NEEDS CONVERSION
        # WIND, wind speed average units km/d NEEDS CONVERSION
        # WMAX, Wind max speed, units km/d NEEDS CONVERSION
        # WINDDIR, Wind direction, units deg (daily average)
        # STAVG, soil temp avg, units deg C
        # STMAX, soil temp max, units deg C
        # STMIN, soil temp min, units deg C


        hrwthr = pd.DataFrame(columns = ["DOY", "HOUR", 
                                         "TGAD", "TMAX", "TMIN",
                                         "RHMXD", "RHUMD", "VPRSD",
                                         "SRAD", "WIND", "WINDDIR", 
                                         "WMAX", "RAIN", "STAVG", 
                                         "STMAX", "STMIN"]).astype({
                                             "DOY" : "str",
                                             "HOUR" : "int",
                                             "TGAD" : "float",
                                             "TMAX" : "float",
                                             "TMIN" : "float",
                                             "RHMXD" : "float",
                                             "RHUMD" : "float",
                                             "VPRSD" : "float",
                                             "SRAD" : "float",
                                             "WIND" : "float",
                                             "WINDDIR" : "float",
                                             "WMAX" : "float",
                                             "RAIN" : "float",
                                             "STAVG" : "float",
                                             "STMAX" : "float",
                                             "STMIN" : "float"
                                         })
        
        # dates = []
        # hours = []
        # avg_air = []
        # max_air = []
        # min_air = []
        # max_rh = []
        # min_rh=[]
        # vp = []
        # sr = []
        # avg_wind = []
        # avg_wind_dir = []
        # max_wind = []
        # precip = []
        # avg_soil = []
        # max_soil = []
        # min_soil = []

        # print("length of row 1: " + str(len(rows[0])))
        # print("length of row 3: " + str(len(rows[2])))

        checkrows = []
        prev_rows = []
        next_rows = []
        
        prev_line_n = []
        check_line_n = []
        next_line_n = []

        # filter years where barometer was not in use
        if len(avg_rows[0]) == 20 \
        or len(avg_rows[2]) == 16:
            # print("file does not contain vp")
            # for row in avg_rows[3:6]:
                # print("length of row: " + str(len(row)))
                # print(row)

            columns1 = ["YEAR", "Day", "HOUR", 
                        "TGAD", "TMAX", "TMIN",
                        "RHMXD", "RHUMD",
                        "SRAD", "WIND", "WINDDIR", 
                        "WMAX", "RAIN", "STAVG", 
                        "STMAX", "STMIN"]
            
            columns1_check = ["YEAR", "Day", "HOUR", 
                        "TGAD", "TMAX", "TMIN",
                        "RHMXD", "RHUMD",
                        "SRAD", "WIND", "WINDDIR", 
                        "WMAX", "RAIN", "STAVG", 
                        "STMAX", "STMIN", "Marker"]
            
            sensor_fails = []
            
            for i, row in enumerate(avg_rows[3:]):
                for value in row:
                    if value == "na":
                        break
                    try:
                        if float(value) == -99999.00\
                        or float(value) == 99999.00:
                            sensor_fails.append(row)
                            break
                    except:
                        break

            for row in sensor_fails:
                print(row)

            readable_rows  = avg_rows[3:]
            rdab_line_num = []

            for rln in range(len(readable_rows)):
                rdab_line_num.append(rln + 4)

            # for f, row in enumerate(avg_rows[3:]):

            #     if all(isinstance(x, (int, float)) for x in row):
            #         readable_rows.append(row)
            #         rdab_line_num.append(f + 4)
    
            rdab = pd.DataFrame(readable_rows, columns = columns1)
            rddates = []
            rdyears = rdab["YEAR"].tolist()
            rddays = rdab["Day"].tolist()
            for d, year in enumerate(rdyears):
                year = year
                day = rddays[d]
                julian_string = str(year + day)
                date = datetime.strptime(julian_string, '%Y%j').date()
                rddates.append(date)
            rdab["DOY"] = rddates
            rdcols = list(rdab.columns)
            rdnew_order = [rdcols[-1]] + rdcols[:-1]
            rdab = rdab[rdnew_order]
            rdab = rdab.fillna(value = np.nan)
            rdab.index = rdab_line_num
            # print("raw dataframe: ")
            # print(rdab)

            # After finding error in values retrieve the row before
            for i, row in enumerate(avg_rows[3:]):
                for value in row:
                    try:
                        num_float = float(value)
                    except:
                        prev_row_n = i + 2
                        prev_row = avg_rows[prev_row_n]
                        prev_line_n.append(prev_row_n + 1)
                        prev_rows.append(prev_row)
                        # prev_line_n.append(prev_row_n + 1)
                        # print(prev_row)
                        break


            # Create Dataframe rows containing value errors
            for ic, crow in enumerate(avg_rows[3:]):
                for cvalue in crow:
                    try:
                        num_float = float(cvalue)
                    except:
                        row_count = ic + 4
                        check_row = crow
                        check_line_n.append(row_count)
                        checkrows.append(check_row)
                        # print(check_row)
                        # print(len(check_row))
                        break
            
            # Create Dataframe of rows after checked row
            for ir, row in enumerate(avg_rows[3:]):
                for value in row:
                    try:
                        num_float = float(value)
                    except:
                        next_row_n = ir + 4
                        next_row = avg_rows[next_row_n]
                        next_line_n.append(next_row_n + 1)
                        next_rows.append(next_row)
                        # print(next_row)
                        break

            for prow in prev_rows:
                prow.append("before check")

            prev_df = pd.DataFrame(prev_rows, columns = columns1_check)
            prev_df.index = prev_line_n
            # print(prev_df)
            # print("\n")

            for crow in checkrows:
                if "before check" in crow:
                    crow.remove("before check")
                crow.append("check")
                # print(len(crow))
                # print(crow)

            check_df = pd.DataFrame(checkrows, columns = columns1_check)
            check_df.index = check_line_n
            # print(check_df)
            # print("\n")

            for nrow in next_rows:
                if "before check" in nrow:
                    nrow.remove("before check")
                if "check" in nrow:
                    nrow.remove("check")
                nrow.append("after check")
            next_df = pd.DataFrame(next_rows, columns = columns1_check)
            next_df.index = next_line_n
            # print(next_df)
            # print("\n")

            # filter rows that are also in check_df
            prev_mask = ~prev_df.index.isin(check_df.index)
            prev_df_filter = prev_df[prev_mask]
            # print(prev_df_filter)

            # print("\n")

            # print(check_df)

            # print("\n")

            # filter out rows that are in check_df
            next_mask = ~next_df.index.isin(check_df.index)
            next_df_filter = next_df[next_mask]
            next_mark = []
            # print(next_df_filter)

            print("\n")

            # merge dataframes and add Dates
            merged_df = pd.concat([prev_df_filter, check_df, next_df_filter]).sort_index()
            dates = []
            years = merged_df["YEAR"].tolist()
            days = merged_df["Day"].tolist()
            for d, year in enumerate(years):
                year = year
                day = days[d]
                julian_string = str(year + day)
                date = datetime.strptime(julian_string, '%Y%j').date()
                dates.append(date)
            merged_df["DOY"] = dates
            cols = list(merged_df.columns)
            new_order = [cols[-1]] + cols[:-1]
            merged_df = merged_df[new_order]

            # output_file = Path(filepath).stem + "_check.csv"
            # merged_df.to_csv(output_file)

            rdab = rdab[~rdab.index.isin(check_df.index)]
            # print("avg dataframe")
            # print(rdab)

            if filepath == r"I:\programming\python\riesel_file_checker\Harmel\Hourly weather\2003ries.txt":
                correction_df = pd.read_excel(r"I:\programming\python\riesel_DB\2003ries_check.xlsx", 
                                              sheet_name = "2003ries_fixes",
                                              index_col = 0)

                rdab = pd.concat([rdab, correction_df]).sort_index()

                rdab = rdab.astype({
                                             "DOY" : "str",
                                             "HOUR" : "str",
                                             "TGAD" : "float",
                                             "TMAX" : "float",
                                             "TMIN" : "float",
                                             "RHMXD" : "float",
                                             "RHUMD" : "float",
                                             "SRAD" : "float",
                                             "WIND" : "float",
                                             "WINDDIR" : "float",
                                             "WMAX" : "float",
                                             "RAIN" : "float",
                                             "STAVG" : "float",
                                             "STMAX" : "float",
                                             "STMIN" : "float"
                })

                # print("corrected dataframe")
                # print(rdab)
            return rdab

            # Print merged_df as string and print with spacing
            # print(merged_df.to_string(col_space = 15))
                        
            print("\n")


        elif len(avg_rows[0]) == 29 \
        or len(avg_rows[2]) == 12:
            
            columns2 = ["YEAR", "Day", "HOUR", 
            "TGAD", "TMAX", "TMIN",
            "RHMXD", "RHUMD", "VPRSD",
            "SRAD", "WIND", "WINDDIR", 
            "WMAX", "RAIN", "STAVG", 
            "STMAX", "STMIN"]
            
            sensor_fails = []
            senseor_f_ln = []
            
            for i, row in enumerate(avg_rows[3:]):

                if len(row) == 17:
                    for value in row:
                        if float(value) == -99999.00 \
                        or float(value) == 99999.00:
                            sensor_fails.append(row)
                            senseor_f_ln.append(i + 4)
                            break

                else:
                    break
            sf_df = pd.DataFrame(sensor_fails, columns = columns2)
            sf_df.index = senseor_f_ln

            dates = []
            sfyears = sf_df["YEAR"].tolist()
            sfdays = sf_df["Day"].tolist()
            for d, year in enumerate(sfyears):
                str_year = str(year)
                str_day = str(sfdays[d])
                str_julian = str_year + str_day
                date = datetime.strptime(str_julian, '%Y%j').date()
                dates.append(date)
            sf_df["DOY"] = dates
            sfcols = list(sf_df.columns)
            sfnew_order = [sfcols[-1]] + sfcols[:-1]
            sf_df = sf_df[sfnew_order]

            print("Rows with Sensor Failures: " + str(len(sf_df.index)))

            # cols = sf_df.columns
            # for col in cols[4:]:
            #     sf_df[col] = sf_df[col].astype(float)
            #     sf_df[col] = sf_df[col].mask(sf_df[col] == -99999.00, np.nan)
            #     sf_df[col] = sf_df[col].mask(sf_df[col] == 99999.00, np.nan)
            # print(sf_df.dtypes)

            print(sf_df)
            
            print("\n")
    
            new_rows = []
            check_rows = []
            index = []
            for i, row in enumerate(avg_rows[3:]):
                # print("row #: " + str(i + 4))
                if len(row) == 15:
                    while len(row) < 17:
                        row.append("nan")
                
                if len(row) == 17:
                    new_rows.append(row)
                    index.append(i + 4)

                elif len(row) < 17:
                    check_rows.append(row)
                    print("Check row #: " + str(i + 4))

                elif len(row) > 17:
                    check_rows.append(row)
                    print("Check row #: " + str(i + 4))
                    break

            for n, row in enumerate(new_rows):
                for rv, val in enumerate(row):
                    if val == "na":
                        new_rows[n][rv] = val.replace("na", "nan")
            # print(new_rows[0:36])

            print("\n")
            df = pd.DataFrame(new_rows, columns = columns2).astype({
                "YEAR" : "int", "Day" : "int", "HOUR" : "float",
                "RHMXD" : "float", "RHUMD" : "float", "VPRSD" : "float",
                "SRAD" : "float", "WIND" : "float", "WINDDIR" : "float",
                "WMAX" : "float", "RAIN" : "float", "STAVG" : "float",
                "STMAX" : "float", "STMIN" : "float"
            })

            dates = []
            dfyears = df["YEAR"].tolist()
            dfdays = df["Day"].tolist()
            for d, year in enumerate(dfyears):
                str_year = str(year)
                str_day = str(dfdays[d])
                str_julian = str_year + str_day
                date = datetime.strptime(str_julian, '%Y%j').date()
                dates.append(date)
            df["DOY"] = dates
            df.index = index
            dfcols = list(df.columns)
            dfnew_order = [dfcols[-1]] + dfcols[:-1]
            df = df[dfnew_order]

            colms = df.columns
            for colm in colms[4:]:
                df[colm] = df[colm].mask(df[colm] == -99999.00, np.nan)
                df[colm] = df[colm].mask(df[colm] == 99999.00, np.nan)

            # df = pd.concat([df, sf_df]).sort_index()

            print("Readable Rows: " + str(len(df.index)))
            print(df)
            print("\n")
            return df

class evappan:
    def read_excel(filepath: "str"):
            headers = ["year", "month", "day", "Hook Gauge (in)", "After fill (in)", "Precipitation (in)", "Calculated Evaporation (in)"]
            # read excel data into pandas dataframe and isolate data
            df = pd.read_excel(filepath)
            df = df.drop(index = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9])
            df = df.iloc[:,[2, 3, 4, 5, 6, 7, 8]]
            df_columns = df.columns.tolist()
            column_dict = dict(zip(df_columns, headers))
            df = df.rename(columns = column_dict)
            df = df.reset_index(drop = True)
            df["Date"] = pd.to_datetime(df[["year", "month", "day"]])
            df = df.iloc[:, [7, 3, 4, 5, 6]]
            return df

class precipitation:

    def read_txt(filepath: "str"):
        rows = []
        with open(filepath, "r") as file:
            for line in file:
                rows.append(line.split())
                
        # logic to determine beginning row of data
        if rows[1][-1] == "Rain(in)"  \
            or rows[1][-1] == "(in)" \
                and rows[2] != []:
            rows = rows[2:]

        elif rows[1][-1] == "Rain(in)" \
            or rows[1][-1] == "(in)" \
                and rows[2] == []:
            rows = rows[3:]

        rain_df = pd.DataFrame(columns = ["Raingauge", "Date", "Time (min)", "Precip (in)"]).astype({"Raingauge" : "str",
                                                                                                "Date" : "str",
                                                                                                "Time (min)" : "str",
                                                                                                "Precip (in)" : "float"})
        # create empty lists to append data
        raingauge = []
        dates = []
        time = []
        precip = []

        for row in rows:
            # print(row)
            raingauge.append(row[0])
            date = str(row[1] + "/" + row[2]  + "/" + row[3])
            dates.append(date)
            time.append(row[4])
            precip.append(row[5])

        # add data from lists to dataframe
        rain_df["Raingauge"] = raingauge
        rain_df["Date"] = dates
        rain_df["Time (min)"] = time
        rain_df["Precip (in)"] = precip
        rain_df["Precip (in)"] = rain_df["Precip (in)"].astype("float")


        # print(rain_df)
# 
        # convert date column to datetime
        rain_df["Date"] = pd.to_datetime(rain_df["Date"])
        # print(rain_df)


        # create new dataframe with daily values
        daily_df = rain_df.groupby([
            rain_df["Date"].dt.year,
            rain_df["Date"].dt.month,
            rain_df["Date"].dt.day
        ]).last().reset_index(drop = True)
        daily_df["Precip (in)"] = daily_df["Precip (in)"].astype("float")
        daily_df["Cumulative Precip (in)"] = daily_df["Precip (in)"].cumsum()
        # print(daily_df)
        # print(sum(daily_df["Precip (in)"]))



        
        buffer_df = daily_df
        buffer_df = buffer_df.set_index(buffer_df["Date"])
        buffer_df["Monthly Precip (in)"] = buffer_df.groupby([buffer_df.index.year, buffer_df.index.month])["Precip (in)"].cumsum()
        # print(buffer_df)

        # create new dataframe with daily values
        monthly_df = buffer_df.groupby([
            buffer_df["Date"].dt.year,
            buffer_df["Date"].dt.month
        ]).last().reset_index(drop = True)
        monthly_df = monthly_df.iloc[:, [0, 1, 5]]
        monthly_df["Cumulative Precip (in)"] = monthly_df["Monthly Precip (in)"].cumsum()
        return(daily_df, monthly_df)

class sediment:

    def read_txt(filepath: "str"):

        # read rows of text files and append rows containing data
        rows = []
        with open(filepath, "r") as file:
            for line in file:
                if len(line.split()) == 7 \
                and line.split()[1].isnumeric():
                    rows.append(line.split())

                elif len(line.split()) == 5 \
                and line.split()[1].isnumeric():
                    rows.append(line.split())
                
                

        rows = rows[2:]

        # If sediment data is subdaily
        if len(rows[0]) == 7:

            sed_df = pd.DataFrame(columns = ["Watershed", "Date", "Time (min)", "Sed conc (ppm)", 
                                            "Sed amount (t/a)"]).astype(
                                                                        {"Watershed" : "str",
                                                                        "Date" : "str",
                                                                        "Time (min)" : "str",
                                                                        "Sed conc (ppm)" : "float",
                                                                        "Sed amount (t/a)" : "float"})
            
            Waterhsed = []
            dates = []
            time = []
            sedconc = []
            sedamt = []

            for row in rows:
                # print(row)
                Waterhsed.append(row[0])
                date = str(row[1] + "/" + row[2]  + "/" + row[3])
                dates.append(date)
                time.append(row[4])
                sedconc.append(row[5])
                sedamt.append(row[6])
            
            sed_df["Watershed"] = Waterhsed
            sed_df["Date"] = dates
            sed_df["Time (min)"] = time
            sed_df["Sed conc (ppm)"] = sedconc
            sed_df["Sed amount (t/a)"] = sedamt

            sed_df["Date"] = pd.to_datetime(sed_df["Date"])

        # if sediment data is daily
        elif len(rows[0]) == 5:

            sed_df = pd.DataFrame(columns = ["Watershed", "Date", 
                                            "Sed amount (t/a)"]).astype(
                                                                        {"Watershed" : "str",
                                                                        "Date" : "str",
                                                                        "Sed amount (t/a)" : "float"})
            
            Waterhsed = []
            dates = []
            sedamt = []

            for row in rows:
                # print(row)
                Waterhsed.append(row[0])
                date = str(row[1] + "/" + row[2]  + "/" + row[3])
                dates.append(date)
                sedamt.append(row[4])
            
            sed_df["Watershed"] = Waterhsed
            sed_df["Date"] = dates
            sed_df["Sed amount (t/a)"] = sedamt

            sed_df["Date"] = pd.to_datetime(sed_df["Date"])

        return sed_df

class runoff:

    def read_subdaily_excel(excel_file):
        df = pd.read_excel(excel_file)
        return df

    def read_subdaily_txt(filepath: "str"):
        rows = []
        with open(filepath, "r") as file:
            for line in file:
                rows.append(line.split())
        # print(file)
        # print(len(rows[2]))

        # try block will read files where data entries begin on row 2 in the txt file
        try:
            if len(rows[1]) == 7:
                
                # create pandas dataframe and format columns
                runoff_df = pd.DataFrame(columns = ["line_num", "site", "date", "time", "time (min)", 
                                                    "flow (cfs)", "flow (in/hr)"]).astype(
                                                        {"line_num" : "int",
                                                        "site" : "str",
                                                        "date" : "str",
                                                        "time" : "str",
                                                        "time (min)" : "int",
                                                        "flow (cfs)" : "float",
                                                        "flow (in/hr)" : "float"})
                # create empty lists to append data
                line_nums = []
                Watershed = []
                dates = []
                time = []
                time_min = []
                flow_cfs = []
                flow_inhr = []
        
                # from row append data to corresponding list
                for n, row in enumerate(rows[1:]):
                    # print(row)
                    line_nums.append(n + 2)
                    Watershed.append(row[0])
                    date = str(row[3] + "/" + row[1]  + "/" + row[2])
                    dates.append(date)
                    time_value = int(row[4])
                    hours = (time_value // 60) % 24
                    minutes = time_value % 60
                    time_str = f"{hours:02d}:{minutes:02d}"
                    if time_str.startswith("24:"):
                        time_str = "00:" + time_str[3:]
                    timestamp = datetime.strptime(time_str, "%H:%M").time()
                    time.append(timestamp)
                    time_min.append(row[4])
                    flow_cfs.append(row[5])
                    flow_inhr.append(row[6])
                runoff_df["line_num"] = line_nums
                runoff_df["site"] = Watershed
                runoff_df["date"] = dates
                runoff_df["time"] = time
                runoff_df["time (min)"] = time_min
                runoff_df["flow (cfs)"] = flow_cfs
                runoff_df["flow (in/hr)"] = flow_inhr
                # print(runoff_df)

                return runoff_df

            # except block will read files that data entries begin on row 3 in txt file
            elif len(rows[1]) != 7:

                # create pandas dataframe and format columns
                runoff_df = pd.DataFrame(columns = ["line_num", "site", "date", "time", "time (min)", 
                                                "flow (cfs)", "flow (in/hr)"]).astype(
                                                        {"line_num" : "int",
                                                        "site" : "str",
                                                        "date" : "str",
                                                        "time" : "str",
                                                        "time (min)" : "int",
                                                        "flow (cfs)" : "float",
                                                        "flow (in/hr)" : "float"})
                # create empty lists to append data
                line_nums = []
                Watershed = []
                dates = []
                time = []
                time_min = []
                flow_cfs = []
                flow_inhr = []

                # from row append data to corresponding list
                for rn, row in enumerate(rows[2:]):
                    # print(row)
                    line_nums.append(rn + 3)
                    Watershed.append(row[0])
                    date = str(row[3] + "/" + row[1]  + "/" + row[2])
                    dates.append(date)
                    time_value = int(row[4])
                    hours = (time_value // 60) % 24
                    minutes = time_value % 60
                    time_str = f"{hours:02d}:{minutes:02d}"
                    if time_str.startswith("24:"):
                        time_str = "00:" + time_str[3:]
                    timestamp = datetime.strptime(time_str, "%H:%M").time()
                    time.append(timestamp)
                    time_min.append(row[4])
                    flow_cfs.append(row[5])
                    flow_inhr.append(row[6])
                runoff_df["line_num"] = line_nums
                runoff_df["site"] = Watershed
                runoff_df["date"] = dates
                runoff_df["time"] = time
                runoff_df["time (min)"] = time_min
                runoff_df["flow (cfs)"] = flow_cfs
                runoff_df["flow (in/hr)"] = flow_inhr
                # print(runoff_df)

                return runoff_df
        except:
            print(filepath + " could not be read")
    
    def read_txt(text_file):
        cols = ["site", "month", "day", "year", "runoff (in)"]
        df = pd.DataFrame(columns = cols)
        with open(text_file) as file:
            lines = file.readlines()
        for line in lines[1:]:
            values = line.split()
            df.loc[len(df)] = [values[0], values[1], values[2], values[3], values[4]]
        df["date"] = pd.to_datetime(df[["year", "month", "day"]])
        df = df.iloc[:, [0, 5, 4]].astype({"site" : "str",
                                           "date" : "datetime64[ns]",
                                           "runoff (in)" : "float"})
        return df


    def read_sutron_txt(sutron_file):
        with open(sutron_file) as file:
            lines = file.readlines()
            file.close()
        first_ln = lines[0].split()
        try:
            data_lsts = []
            cols = ["line_num", "datetime", "date", "time", "time (min)", "s level (ft)", "l level (ft)"]
            for l, line in enumerate(lines):
                values = line.split(",")
                
                data = []
                # print(values)
                if len(values) == 7 or len(values) == 6:
                    try:
                        year = values[2]
                        julian_day = values[3]
                        date_string = f"{year}-{julian_day}"
                        date = datetime.strptime(date_string, "%Y-%j").date()
                    except:
                        year = values[3]
                        julian_day = values[2]
                        date_string = f"{year}-{julian_day}"
                        date = datetime.strptime(date_string, "%Y-%j").date()
                    time_min = int(values[4])
                    hours = (time_min // 60) % 24
                    minutes = time_min % 60
                    time_str = f"{hours:02d}:{minutes:02d}"
                    if time_str.startswith("24:"):
                        time_str = "00:" + time_str[3:]
                    line_num = l + 1
                    time = datetime.strptime(time_str, "%H:%M").time()
                    timestamp = datetime.combine(date, time)
                    s_level = values[5]
                    l_level = np.nan
                    # fn_proc_block = "jackass"
                    data.extend([line_num, timestamp, date, time, time_min, s_level, l_level])
                    data_lsts.append(data)

                elif len(values) > 7:
                    try:
                        year = values[2]
                        julian_day = values[3]
                        date_string = f"{year}-{julian_day}"
                        date = datetime.strptime(date_string, "%Y-%j").date()
                    except:
                        year = values[3]
                        julian_day = values[2]
                        date_string = f"{year}-{julian_day}"
                        date = datetime.strptime(date_string, "%Y-%j").date()
                    time_min = int(values[4])
                    hours = (time_min // 60) % 24
                    minutes = time_min % 60
                    time_str = f"{hours:02d}:{minutes:02d}"
                    if time_str.startswith("24:"):
                        time_str = "00:" + time_str[3:]
                    line_num = l + 1
                    time = datetime.strptime(time_str, "%H:%M").time()
                    timestamp = datetime.combine(date, time)
                    # print(timestamp)
                    s_level = values[5]
                    l_level = values[6]
                    data.extend([line_num, timestamp, date, time, time_min, s_level, l_level])
                    data_lsts.append(data)

            if data_lsts != []:
                sutron_df = pd.DataFrame(data_lsts, columns = cols).astype({
                    "line_num" : "int",
                    "datetime" : "datetime64[ns]",
                    "date" : "str",
                    "time" : "str",
                    "time (min)" : "int",
                    "s level (ft)" : "float",
                    "l level (ft)" : "float",
                })
            sutron_df["fn_proc_block"] = "1"
            sutron_df["sampling interval (min)"] = sutron_df["time (min)"].diff().fillna(sutron_df["time (min)"])
            sutron_df = sutron_df.loc[:, ["line_num", "datetime", "date", "time",
                            "time (min)", "sampling interval (min)",
                            "s level (ft)", "l level (ft)", "fn_proc_block"]]
            allowed_intervals = [5, 10, 15]
            is_not_allowed = ~sutron_df["sampling interval (min)"].isin(allowed_intervals)

            sutron_df["sampling interval (min)"] = np.where(
                is_not_allowed, 
                np.nan, 
                sutron_df["sampling interval (min)"]
)

            forward_median = (
            sutron_df["sampling interval (min)"]
            .iloc[::-1]  # Reverse the dataframe temporarily to look forward
            .rolling(window=7, min_periods=1)
            .median()
            .iloc[::-1]  # Reverse back to normal order
)
            sutron_df["sampling interval (min)"] = sutron_df["sampling interval (min)"].fillna(forward_median)
            sutron_df["sampling interval (min)"] = sutron_df["sampling interval (min)"].bfill()
            # sutron_df["sampling interval (min)"] = (sutron_df["sampling interval (min)"].rolling(window=7, center=True, min_periods=1) \
            #                 .apply(lambda x: x.mode()[0] if not x.mode().empty else x.iloc[3]))
            return sutron_df
        
        except:
            try:
                        data = []
                        cols = ["line_num", "date", "time", "entry_id", "logger?", "time (min)", "s level (ft)", "l level (ft)", "battery (v)"]
                        for line in lines:
                            if '"' in line:
                                line = line.replace('"', '')
                            if "," in line:
                                line = line.replace(",", " ")
                            if "\t" in line:
                                line = line.replace("\t", " ")
                            values = line.strip()
                            # print(values)
                            data_lst = []
                            data.append(values.split(" "))
                            # for d in data:
                            #     print(d)
                        for e, entry in enumerate(data):
                            if len(entry) == 6:
                                data[e].insert(6, np.nan)
                                data[e].insert(7, np.nan)
                            elif len(entry) == 7:
                                data[e].insert(6, np.nan)
                            data[e].insert(0, e + 1)
                            # print(data[e])
                        sutron_df = pd.DataFrame(data, columns = cols).astype({
                            "line_num" : "int",
                            "date" : "str",
                            "time" : "str",
                            "entry_id" :"int",
                            "logger?" : "int",
                            "time (min)" : "int",
                            "s level (ft)" : "float",
                            "l level (ft)" : "float",
                            "battery (v)" : "float"
                        })
                        # sutron_df["date"] = pd.to_datetime(sutron_df["date"], format = "mixed")
                        # time_d = pd.to_timedelta(sutron_df["time (min)"], units = "m")
                        # sutron_df["time"] = (time_d.dt.components.hours.astype(str).str.zfill(2) + ':' + 
                        #                      time_d.dt.components.minutes.astype(str).str.zfill(2))
                        # sutron_df["date"] = pd.to_datetime(sutron_df["date"], format='mixed')
                        # sutron_df["time"] = pd.to_datetime(sutron_df["time"], format = "%H:%M:%S").dt.time
                        combined_strings = sutron_df["date"].astype(str) + " " + sutron_df["time"].astype(str)
                        sutron_df["datetime"] = pd.to_datetime(combined_strings, format="mixed")
                        # sutron_df["datetime"] = pd.to_datetime(sutron_df["date"] + " " + sutron_df["time"], format = "mixed")
                        # sutron_df.set_index(sutron_df["datetime"], inplace = True)
                        sutron_df = sutron_df.sort_values(by = "datetime")
                        sutron_df = sutron_df.iloc[:, [0, 9, 1, 2, 5, 6, 7]]
                        sutron_df["fn_proc_block"] = "2"
                        sutron_df["sampling interval (min)"] = sutron_df["time (min)"].diff().fillna(sutron_df["time (min)"])
                        sutron_df = sutron_df.loc[:, ["line_num", "datetime", "date", "time",
                            "time (min)", "sampling interval (min)",
                            "s level (ft)", "l level (ft)", "fn_proc_block"]]
                        # sutron_df["sampling interval (min)"] = (sutron_df["sampling interval (min)"].rolling(window=7, center=True, min_periods=1) \
                        #                 .apply(lambda x: x.mode()[0] if not x.mode().empty else x.iloc[3]))
                        # print(sutron_df)
                        allowed_intervals = [5, 10, 15]
                        is_not_allowed = ~sutron_df["sampling interval (min)"].isin(allowed_intervals)

                        sutron_df["sampling interval (min)"] = np.where(
                            is_not_allowed, 
                            np.nan, 
                            sutron_df["sampling interval (min)"]
            )

                        forward_median = (
                        sutron_df["sampling interval (min)"]
                        .iloc[::-1]  # Reverse the dataframe temporarily to look forward
                        .rolling(window=7, min_periods=1)
                        .median()
                        .iloc[::-1]  # Reverse back to normal order
            )
                        sutron_df["sampling interval (min)"] = sutron_df["sampling interval (min)"].fillna(forward_median)
                        sutron_df["sampling interval (min)"] = sutron_df["sampling interval (min)"].bfill()
                        return sutron_df

            except:
                data_lsts = []
                cols = ["line_num", "datetime", "date", "time", "time (min)", "s level (ft)", "l level (ft)"]
                for n, line in enumerate(lines):
                    data = []
                    if '"' in line:
                        line = line.replace('"', '')
                    if "," in line:
                        line = line.replace(",", " ")
                    if "\t" in line:
                        line = line.replace("\t", " ")
                    values = line.strip().split(" ")
                    # print(values)

                    if len(values) == 7 or len(values) == 6:
                        num_line = n + 1
                        date = datetime.strptime(values[0], "%Y-%m-%d")
                        time = datetime.strptime(values[1], "%H:%M:%S").time()
                        time_min = values[4]
                        s_level = values[5]
                        l_level = np.nan
                        timestamp = datetime.combine(date, time)
                        data.extend([num_line, timestamp, date, time, time_min, s_level, l_level])
                        data_lsts.append(data)
                    elif len(values) == 8:
                        num_line = n + 1
                        date = datetime.strptime(values[0], "%Y-%m-%d")
                        time = datetime.strptime(values[1], "%H:%M:%S").time()
                        time_min = values[4]
                        s_level = values[5]
                        l_level = values[6]
                        timestamp = datetime.combine(date, time)
                        data.extend([num_line, timestamp, date, time, time_min, s_level, l_level])
                        data_lsts.append(data)
                sutron_df = pd.DataFrame(data_lsts, columns = cols).astype({
                    "line_num" : "int",
                    "datetime" : "datetime64[ns]",
                    "date" : "str",
                    "time" : "str",
                    "time (min)" : "int",
                    "s level (ft)" : "float",
                    "l level (ft)" : "float",
                })
                sutron_df["fn_proc_block"] = "3"
                sutron_df["sampling interval (min)"] = sutron_df["time (min)"].diff().fillna(sutron_df["time (min)"])
                sutron_df = sutron_df.loc[:, ["line_num", "datetime", "date", "time",
                                          "time (min)", "sampling interval (min)",
                                          "s level (ft)", "l level (ft)", "fn_proc_block"]]
                # sutron_df["sampling interval (min)"] = (sutron_df["sampling interval (min)"].rolling(window=7, center=True, min_periods=1) \
                # .apply(lambda x: x.mode()[0] if not x.mode().empty else x.iloc[3]))
                allowed_intervals = [5, 10, 15]
                is_not_allowed = ~sutron_df["sampling interval (min)"].isin(allowed_intervals)

                sutron_df["sampling interval (min)"] = np.where(
                    is_not_allowed, 
                    np.nan, 
                    sutron_df["sampling interval (min)"]
    )

                forward_median = (
                sutron_df["sampling interval (min)"]
                .iloc[::-1]  # Reverse the dataframe temporarily to look forward
                .rolling(window=7, min_periods=1)
                .median()
                .iloc[::-1]  # Reverse back to normal order
    )
                sutron_df["sampling interval (min)"] = sutron_df["sampling interval (min)"].fillna(forward_median)
                sutron_df["sampling interval (min)"] = sutron_df["sampling interval (min)"].bfill()

                # sutron_df["sampling interval (min)"] = np.where(
                # is_not_allowed, 
                # rolling_median, 
                # sutron_df["sampling interval (min)"]
                # )
                return sutron_df


class automation:

    def automate_runoff(site, root_folder):
        root_folder = rf"I:\programming\runoff\raw_logger_files\\{site}"

        sut = runoff
        rc = cal.runoff_calculator()
        
        flow_rate = pd.DataFrame(columns=[
            "file_name", "line_num", "site", "date", "time", "time (min)", "sampling interval (min)", "s level (ft)", "l level (ft)", 
            "discharge rate (cfs)", "runoff rate (in/hr)", "raw runoff (mm)", "raw runoff (in)",  
            "l discharge rate (cfs)", "l runoff rate (in/hr)", "l raw runoff (mm)", "l raw runoff (in)", "fn_proc_block"
        ]).astype({
            "file_name" : "str", "line_num" : "int", "site": "str", "date": "datetime64[ns]", "time": "datetime64[ns]", "time (min)": "float",
            "sampling interval (min)" : "int", "s level (ft)": "float", "l level (ft)": "float", "discharge rate (cfs)": "float",
            "runoff rate (in/hr)": "float", "raw runoff (mm)": "float", "raw runoff (in)": "float",
            "l discharge rate (cfs)" : "float", "l runoff rate (in/hr)" : "float", "l raw runoff (mm)" : "float", "l raw runoff (in)" : "float", "fn_proc_block" : "str"
        })

        file_paths = glob.glob(root_folder + "//" + "*.dat")
        files = [os.path.basename(path).split("/")[-1] for path in file_paths]

        for f, file in enumerate(file_paths):
            try:
                parts = Path(file).parts
                index = parts.index("raw_logger_files")
                site_name = parts[index + 1]
                print(f"{site_name:<5} |    raw data file {f + 1:02} out of {len(file_paths):02}: {file}")
                sutron = sut.read_sutron_txt(file)
                sutron.insert(1, "site", site)
                
                flow_calculator = rc.create_flow_calculator(site, sutron)
                flow_calculator["datetime"] = pd.to_datetime(flow_calculator["datetime"])
                flow_calculator.set_index("datetime", inplace=True)

                flow_calculator.insert(0, "file_name", files[f])

                flow_calculator["raw runoff (in)"] = flow_calculator["raw runoff (mm)"] / 25.4
                flow_calculator["l raw runoff (in)"] = flow_calculator["l raw runoff (mm)"] / 25.4
                # print(flow_calculator)
                flow_rate = pd.concat([flow_rate, flow_calculator], ignore_index=True)
                flow_rate["date"] = pd.to_datetime(flow_rate["date"], format = "mixed")
                # flow_rate["sampling interval (min)"] = (flow_rate["sampling interval (min)"].rolling(window=7, center=True, min_periods=1) \
                #                             .apply(lambda x: x.mode()[0] if not x.mode().empty else x.iloc[3]))

                # flow_rate["sampling interval (min)"] = (
                #         flow_rate["sampling interval (min)"]
                #         .rolling(window=7, center=True, min_periods=1)
                #         .median()
                # )

            except Exception as e:
                print(f"Error processing {files[f]}: {e}")

        # print(flow_rate)

        flow_rate = flow_rate.drop_duplicates(subset = ["date", "time"], keep = "first")
        ts = pd.to_datetime(flow_rate["date"].astype(str) + " " + flow_rate["time"].astype(str), format = "mixed")
        flow_rate.insert(0, "timestamp", ts)

        flow_rate["timestamp"] = pd.to_datetime(flow_rate["timestamp"], errors = "coerce").dt.round("5min")
        flow_rate = (
        flow_rate.sort_values("timestamp")
        .drop_duplicates(subset = "timestamp" , keep="first")
        .reset_index(drop=True)
    )

        raw_diff = flow_rate["timestamp"].diff().dt.total_seconds() / 60
        flow_rate["schedule (min)"] = raw_diff.where(raw_diff.isin([5, 10, 15])).ffill().bfill()        

        block_id = (flow_rate["schedule (min)"] != flow_rate["schedule (min)"].shift()).cumsum()

        grids = []

        for _, group in flow_rate.groupby(block_id):
            step = int(group["schedule (min)"].iloc[0])
            grids.append(
                pd.date_range(
                    start=group["timestamp"].iloc[0],
                    end=group["timestamp"].iloc[-1],
                    freq=f"{step}min"
                )
            )

        full_index = grids[0].append(grids[1:]) if len(grids) > 1 else grids[0]
        full_index = full_index.drop_duplicates()

        flow_rate = flow_rate.set_index("timestamp").reindex(full_index)
        flow_rate.index.name = "timestamp"

        flow_rate["sampling interval (min)"] = flow_rate["schedule (min)"].ffill().astype(int)
        flow_rate = flow_rate.drop(columns=["schedule (min)"])

        flow_rate = flow_rate.reset_index()
        
        return flow_rate


    def automate_reported_runoff(site, root_folder):
        root_folder = rf"I:\programming\runoff\daren_reported_runoff\\{site}"
        r = runoff

        reported_ro = pd.DataFrame(columns = ["file_name", "line_num", "site", "date", "time", "time (min)", 
                                                    "flow (cfs)", "flow (in/hr)"]).astype(
                                                            {"file_name" : "str",
                                                            "line_num" : "int",
                                                            "site" : "str",
                                                            "date" : "str",
                                                            "time" : "str",
                                                            "time (min)" : "int",
                                                            "flow (cfs)" : "float",
                                                            "flow (in/hr)" : "float"})
        
        file_paths = glob.glob(root_folder + "//" + "*.txt")
        files = [os.path.basename(path).split("/")[-1] for path in file_paths]
        # print(file_paths)

        for f, file in enumerate(file_paths):
            try:
                parts = Path(file).parts
                index = parts.index("daren_reported_runoff")
                site_name = parts[index + 1]
                print(f"{site_name:<5} |    reported data file {f + 1:02} out of {len(file_paths):02}: {file}")
                ro = r.read_subdaily_txt(file)
                ro.insert(0, "file_name", files[f])
                reported_ro = pd.concat([reported_ro, ro], ignore_index = True)
                reported_ro["date"] = pd.to_datetime(reported_ro["date"], format = "mixed")

            except Exception as e:
                        print(f"Error processing {files[f]}: {e}")

        return reported_ro

    def automate_merge(site, raw_dat_chunk, report_dat_chunk):
        raw_dat = raw_dat_chunk.copy()

        target_cols = [
        "discharge rate (cfs)", "runoff rate (in/hr)", "raw runoff (mm)", "raw runoff (in)",  
        "l discharge rate (cfs)", "l runoff rate (in/hr)", "l raw runoff (mm)", "l raw runoff (in)"
        ]

        f_cols = [c for c in target_cols if c in raw_dat.columns]

        raw_dat = raw_dat[(raw_dat[f_cols]).notna().any(axis=1)].round(4)

        report_dat = report_dat_chunk.copy()

        raw_dat["date"] = pd.to_datetime(raw_dat["date"], format = "mixed")
        report_dat["date"] = pd.to_datetime(report_dat["date"], format = "mixed")

        raw_dat["time (min)"] = (raw_dat["time (min)"]).astype(int)
        report_dat["time (min)"] = (report_dat["time (min)"]).astype(int)

        raw_dat["raw_index"] = raw_dat.index
        report_dat["report_index"] = report_dat.index

        merged_dat = pd.merge(
            report_dat[["report_index", "file_name", "line_num", "site", "date", "time (min)", "flow (cfs)"]],
            raw_dat[["timestamp", "date", "time (min)", "sampling interval (min)", "raw_index", "file_name", "line_num", "s level (ft)", "l level (ft)", "discharge rate (cfs)", "l discharge rate (cfs)"]],
            on = ["date", "time (min)"],
            how = "inner"
        )

        merged_dat = merged_dat.rename(columns = {
            "file_name_x" : "daren_file_name",
            "line_num_x" : "daren_line_num",
            "flow (cfs)" : "daren flow (cfs)",
            "file_name_y" : "raw_file_name",
            "line_num_y" : "raw_line_num",
            "s level (ft)" : "raw s level (ft)",
            "l level (ft)" : "raw l level (ft)",
            "discharge rate (cfs)" : "raw s discharge rate (cfs)",
            "l discharge rate (cfs)" : "raw l discharge rate (cfs)"
        })

        return merged_dat

    def automate_l_q_check(comparison_df):
        # Fix the UnboundLocalError by initializing a default empty fallback
        l_q_comparison = pd.DataFrame()
        
        if comparison_df is not None and not comparison_df.empty:
            # Isolate the columns
            l_discharge = comparison_df["raw l discharge rate (cfs)"].astype(float)
            daren_flow = comparison_df["daren flow (cfs)"].astype(float)
            
            # 1. Check that it's not NaN
            not_nan_mask = l_discharge.notna()
            
            # 2. Use np.isclose with your 0.0005 tolerance instead of strict '=='
            # This protects against floating-point binary rounding discrepancies
            matching_mask = np.isclose(l_discharge, daren_flow, rtol=0.0005)
            
            # Combine the masks
            valid_mask = not_nan_mask & matching_mask
            
            # Slice out the matching rows safely
            l_q_comparison = comparison_df.loc[valid_mask].copy()
                
        return l_q_comparison

    def automate_runoff_comparison(site, raw_root_folder, report_root_folder):
        # raw_root_folder = r"I:\programming\runoff\raw_logger_files\\{site}"
        # report_root_folder = r"I:\programming\runoff\daren_reported_runoff\\{site}"
        smpl_int_output_folder = r"I:\programming\runoff\scatter_plots\sampling_intervals"

        raw_results = automation.automate_runoff(site, raw_root_folder)
        reported_results = automation.automate_reported_runoff(site, report_root_folder)

        raw_results["date"] = pd.to_datetime(raw_results["date"], format = "mixed")
        reported_results["date"] = pd.to_datetime(reported_results["date"], format = "mixed")

        raw_results["time (min)"] = (raw_results["time (min)"]).astype(float)

        # raw_results["sampling interval (min)"] = (raw_results["sampling interval (min)"].rolling(window=7, center=True, min_periods=1) \
        #                             .apply(lambda x: x.mode()[0] if not x.mode().empty else x.iloc[3]))


    #     rolling_median = (
    #     raw_results["sampling interval (min)"]
    #     .rolling(window=7, center=True, min_periods=1)
    #     .median()
    # )
        allowed_intervals = [5, 10, 15]

    #     is_not_allowed = ~raw_results["sampling interval (min)"].isin(allowed_intervals)

    #     raw_results["sampling interval (min)"] = np.where(
    #     is_not_allowed, 
    #     rolling_median, 
    #     raw_results["sampling interval (min)"]
    # )

        reported_results["time (min)"] = (reported_results["time (min)"]).astype(float)

        # print(raw_results[~raw_results["sampling interval (min)"].isin(allowed_intervals)])

        # create_plots.sutron_sampling_interval(site, raw_results, smpl_int_output_folder)

        merged_data = automation.automate_merge(site, raw_results, reported_results)

        flow = merged_data["daren flow (cfs)"].astype(float)
        discharge = merged_data["raw s discharge rate (cfs)"].astype(float)
        l_discharge = merged_data["raw l discharge rate (cfs)"].astype(float)
        is_consistent = (np.isclose(flow, discharge, rtol = 0.0005)) | (np.isclose(flow, l_discharge, rtol = 0.0005))

        comparison = merged_data.loc[is_consistent].copy()

        return comparison

class create_plots:

    def sutron_sampling_interval(site, raw_results, output_folder = None):
                    dates = pd.to_datetime(raw_results["date"], format = "mixed")
                    smpl_ints = raw_results["sampling interval (min)"].astype(float)

                    plt.figure(figsize=(10, 6))

                    plt.scatter(dates, smpl_ints, color='blue', alpha=0.6, edgecolors='none', 
                        label='sampling interval (min)')

                    plt.title(f"Sampling intervals Over Time - Site {site}", fontsize=14, pad=15)
                    plt.xlabel("Date)", fontsize=11)
                    plt.ylabel("Sampling Interval (min)", fontsize=11)
                    plt.legend(loc='upper left', frameon=True)
                    plt.grid(True, linestyle='--', alpha=0.5)
                    plt.tight_layout()

                    if output_folder:
                        os.makedirs(output_folder, exist_ok=True)
                        save_path = os.path.join(output_folder, f"{site}_sampling_intervals.png")
                        plt.savefig(save_path, dpi=300)
                        print(f"Saved visualization matrix to: {save_path}")
                        plt.close() # Instantly frees memory blocks
                    
                    else:
                        plt.show()

    def runoff_comparison(site, comparison_df, output_folder = None):
                    dates = pd.to_datetime(comparison_df["date"], format = "mixed")
                    x_daren = comparison_df["daren flow (cfs)"].astype(float)
                    y_raw_s = comparison_df["raw s discharge rate (cfs)"].astype(float)
                    y_raw_l = comparison_df["raw l discharge rate (cfs)"].astype(float)

                    plt.figure(figsize=(10, 6))

                    plt.scatter(dates, x_daren, color='blue', alpha=0.6, edgecolors='none', 
                        label='daren discharge rate (cfs)')
                    plt.scatter(dates, y_raw_s, color='red', marker='D', alpha=0.7, edgecolors='none', 
                                        label='Raw s discharge Rate (cfs)')
                    plt.scatter(dates, y_raw_l, color='black', marker='D', alpha=0.7, edgecolors='none', 
                        label='Raw l discharge Rate (cfs)')

                    plt.title(f"Flow Correlation & Consistency Evaluation - Site {site}", fontsize=14, pad=15)
                    plt.xlabel("Date)", fontsize=11)
                    plt.ylabel("Discharge Rate (cfs)", fontsize=11)
                    plt.legend(loc='upper left', frameon=True)
                    plt.grid(True, linestyle='--', alpha=0.5)
                    plt.tight_layout()

                    if output_folder:
                        os.makedirs(output_folder, exist_ok=True)
                        save_path = os.path.join(output_folder, f"{site}/{site}_flow_comparison.png")
                        plt.savefig(save_path, dpi=300)
                        print(f"Saved visualization matrix to: {save_path}")
                        plt.close() # Instantly frees memory blocks
                    
                    else:
                        plt.show()

    def first_last_s_q_scatter(site, summary_df, save_filepath):
        """
        Generates side-by-side boxplots for First vs Last Large Discharge rates 
        plotted across each unique Date on the X-axis.
        """
        if summary_df is None or summary_df.empty:
            print(f"Skipping boxplot for Site {site}: No summary data available.")
            return

        if "date" not in summary_df.columns:
            local_df = summary_df.reset_index()
        else:
            local_df = summary_df.copy()

        # 1. Reshape ("melt") the data from wide to long format so Seaborn can group it
        # This transforms columns into rows categorized by an identifier column
        melted_df = local_df.melt(
            id_vars=["date"], 
            value_vars=["first_s_discharge", "last_s_discharge"],
            var_name="Discharge_Type", 
            value_name="Discharge_Rate"
        )

        # Convert the type labels to clean display labels
        melted_df["Discharge_Type"] = melted_df["Discharge_Type"].map({
            "first_s_discharge": "First S Discharge",
            "last_s_discharge": "Last S Discharge"
        })

        # Sort by date string or object to keep the timeline chronological on the axis
        melted_df = melted_df.sort_values("date")

        # 2. Initialize the plot layout workspace
        plt.figure(figsize=(12, 6))
        
        # 3. Use Seaborn to plot side-by-side boxplots grouped by Date
        sns.scatterplot(
            data=melted_df,
            x="date",
            y="Discharge_Rate",
            hue="Discharge_Type",
            palette=["#1f77b4", "#ff7f0e"], # Custom Blue and Orange color scheme
        )

        # 4. Clean up design labels and layout structure
        plt.title(f"Overall s Discharge Rate Distribution - Site {site}", fontsize=14, pad=15)
        plt.xlabel("Date", fontsize=11)
        plt.ylabel("s Discharge Rate (cfs)", fontsize=11)
        
        # Rotate the date text labels slightly if your dataset spans across many days
        plt.xticks(rotation=45, ha='right')
        
        plt.legend(title="Discharge Metrics", loc="upper left")
        plt.grid(True, linestyle='--', alpha=0.5, axis='y')
        plt.tight_layout()

        # 5. Handle automatic subfolder path creation safely
        save_path = os.path.join(save_filepath, f"{site}/{site}_s_Q_overall_scatter.png")
        # os.makedirs(parent_folder, exist_ok=True)

        # Save to disk
        plt.savefig(save_path, dpi=300)
        print(f"Successfully saved timeline distribution boxplot to: {save_path}")
        plt.close() # Free graphics engine RAM blocks immediately

    def first_last_l_q_scatter(site, summary_df, save_filepath):
        """
        Generates side-by-side boxplots for First vs Last Large Discharge rates 
        plotted across each unique Date on the X-axis.
        """
        if summary_df is None or summary_df.empty:
            print(f"Skipping boxplot for Site {site}: No summary data available.")
            return

        if "date" not in summary_df.columns:
            local_df = summary_df.reset_index()
        else:
            local_df = summary_df.copy()

        # 1. Reshape ("melt") the data from wide to long format so Seaborn can group it
        # This transforms columns into rows categorized by an identifier column
        melted_df = local_df.melt(
            id_vars=["date"], 
            value_vars=["first_l_discharge", "last_l_discharge"],
            var_name="Discharge_Type", 
            value_name="Discharge_Rate"
        )

        # Convert the type labels to clean display labels
        melted_df["Discharge_Type"] = melted_df["Discharge_Type"].map({
            "first_l_discharge": "First L Discharge",
            "last_l_discharge": "Last L Discharge"
        })

        # Sort by date string or object to keep the timeline chronological on the axis
        melted_df = melted_df.sort_values("date")

        # 2. Initialize the plot layout workspace
        plt.figure(figsize=(12, 6))
        
        # 3. Use Seaborn to plot side-by-side boxplots grouped by Date
        sns.scatterplot(
            data=melted_df,
            x="date",
            y="Discharge_Rate",
            hue="Discharge_Type",
            palette=["#1f77b4", "#ff7f0e"], # Custom Blue and Orange color scheme
        )

        # 4. Clean up design labels and layout structure
        plt.title(f"Overall l Discharge Rate Distribution - Site {site}", fontsize=14, pad=15)
        plt.xlabel("Date", fontsize=11)
        plt.ylabel("l Discharge Rate (cfs)", fontsize=11)
        
        # Rotate the date text labels slightly if your dataset spans across many days
        plt.xticks(rotation=45, ha='right')
        
        plt.legend(title="Discharge Metrics", loc="upper left")
        plt.grid(True, linestyle='--', alpha=0.5, axis='y')
        plt.tight_layout()

        # 5. Handle automatic subfolder path creation safely
        save_path = os.path.join(save_filepath, f"{site}/{site}_l_Q_overall_scatter.png")
        # os.makedirs(parent_folder, exist_ok=True)

        # Save to disk
        plt.savefig(save_path, dpi=300)
        print(f"Successfully saved timeline distribution scatter to: {save_path}")
        plt.close() # Free graphics engine RAM blocks immediately

    def total_runoff_scatter(site, daily_discharge_df, save_filepath):
        """
        Generates side-by-side boxplots for total runoff 
        plotted across each unique Date on the X-axis.
        """
        if daily_discharge_df is None or daily_discharge_df.empty:
            print(f"Skipping scatter for Site {site}: No summary data available.")
            return

        if "date" not in daily_discharge_df.columns:
            local_df = daily_discharge_df.reset_index()
        else:
            local_df = daily_discharge_df.copy()


        # 2. Initialize the plot layout workspace
        plt.figure(figsize=(12, 6))
        
        # 3. Use Seaborn to plot side-by-side scatter grouped by Date
        sns.scatterplot(
            data=local_df,
            x="date",
            y="total_runoff (mm)",
            palette=["#1f77b4"], # Custom Blue 
        )

        # 4. Clean up design labels and layout structure
        plt.title(f"Total runoff (mm) - Site {site}", fontsize=14, pad=15)
        plt.xlabel("Date", fontsize=11)
        plt.ylabel("Runoff (mm)", fontsize=11)
        
        # Rotate the date text labels slightly if your dataset spans across many days
        plt.xticks(rotation=45, ha='right')
        
        plt.legend(title="Discharge Metrics", loc="upper left")
        plt.grid(True, linestyle='--', alpha=0.5, axis='y')
        plt.tight_layout()

        # 5. Handle automatic subfolder path creation safely
        save_path = os.path.join(save_filepath, f"{site}/{site}_total_runoff.png")
        # os.makedirs(parent_folder, exist_ok=True)

        # Save to disk
        plt.savefig(save_path, dpi=300)
        print(f"Successfully saved timeline distribution scatter to: {save_path}")
        plt.close() # Free graphics engine RAM blocks immediately

    def first_last_s_box(site, summary_df, save_filepath):
        """
        Generates side-by-side boxplots for First vs Last Large Discharge rates 
        plotted across each unique Date on the X-axis.
        """
        if summary_df is None or summary_df.empty:
            print(f"Skipping boxplot for Site {site}: No summary data available.")
            return

        if "date" not in summary_df.columns:
            local_df = summary_df.reset_index()
        else:
            local_df = summary_df.copy()

        # 1. Reshape ("melt") the data from wide to long format so Seaborn can group it
        # This transforms columns into rows categorized by an identifier column
        melted_df = local_df.melt(
            id_vars=["date"], 
            value_vars=["first_s_discharge", "last_s_discharge"],
            var_name="Discharge_Type", 
            value_name="Discharge_Rate"
        )

        # Convert the type labels to clean display labels
        melted_df["Discharge_Type"] = melted_df["Discharge_Type"].map({
            "first_s_discharge": "First S Discharge",
            "last_s_discharge": "Last S Discharge"
        })

        # Sort by date string or object to keep the timeline chronological on the axis
        melted_df = melted_df.sort_values("date")

        # 2. Initialize the plot layout workspace
        plt.figure(figsize=(12, 6))
        
        # 3. Use Seaborn to plot side-by-side boxplots grouped by Date
        sns.boxplot(
            data=melted_df,
            x="Discharge_Type",
            y="Discharge_Rate",
            hue="Discharge_Type",
            palette=["#1f77b4", "#ff7f0e"], # Custom Blue and Orange color scheme
        )

        # 4. Clean up design labels and layout structure
        plt.title(f"Overall S Discharge Rate Distribution - Site {site}", fontsize=14, pad=15)
        plt.xlabel("Date", fontsize=11)
        plt.ylabel("s Discharge Rate (cfs)", fontsize=11)
        
        # Rotate the date text labels slightly if your dataset spans across many days
        plt.xticks(rotation=45, ha='right')
        
        plt.legend(title="Discharge Metrics", loc="upper left")
        plt.grid(True, linestyle='--', alpha=0.5, axis='y')
        plt.tight_layout()

        # 5. Handle automatic subfolder path creation safely
        save_path = os.path.join(save_filepath, f"{site}/{site}_l_s_overall_comparison.png")
        # os.makedirs(parent_folder, exist_ok=True)

        # Save to disk
        plt.savefig(save_path, dpi=300)
        print(f"Successfully saved timeline distribution boxplot to: {save_path}")
        plt.close() # Free graphics engine RAM blocks immediately

    def first_last_q_box(site, summary_df, save_filepath):
        """
        Generates side-by-side boxplots for First vs Last Large Discharge rates 
        plotted across each unique Date on the X-axis.
        """
        if summary_df is None or summary_df.empty:
            print(f"Skipping boxplot for Site {site}: No summary data available.")
            return

        if "date" not in summary_df.columns:
            local_df = summary_df.reset_index()
        else:
            local_df = summary_df.copy()

        # 1. Reshape ("melt") the data from wide to long format so Seaborn can group it
        # This transforms columns into rows categorized by an identifier column
        melted_df = local_df.melt(
            id_vars=["date"], 
            value_vars=["first_l_discharge", "last_l_discharge"],
            var_name="Discharge_Type", 
            value_name="Discharge_Rate"
        )

        # Convert the type labels to clean display labels
        melted_df["Discharge_Type"] = melted_df["Discharge_Type"].map({
            "first_l_discharge": "First L Discharge",
            "last_l_discharge": "Last L Discharge"
        })

        # Sort by date string or object to keep the timeline chronological on the axis
        melted_df = melted_df.sort_values("date")

        # 2. Initialize the plot layout workspace
        plt.figure(figsize=(12, 6))
        
        # 3. Use Seaborn to plot side-by-side boxplots grouped by Date
        sns.boxplot(
            data=melted_df,
            x="Discharge_Type",
            y="Discharge_Rate",
            hue="Discharge_Type",
            palette=["#1f77b4", "#ff7f0e"], # Custom Blue and Orange color scheme
            width=0.6
        )

        # 4. Clean up design labels and layout structure
        plt.title(f"Overall l Discharge Rate Distribution - Site {site}", fontsize=14, pad=15)
        plt.xlabel("Date", fontsize=11)
        plt.ylabel("l Discharge Rate (cfs)", fontsize=11)
        
        # Rotate the date text labels slightly if your dataset spans across many days
        plt.xticks(rotation=45, ha='right')
        
        plt.legend(title="Discharge Metrics", loc="upper left")
        plt.grid(True, linestyle='--', alpha=0.5, axis='y')
        plt.tight_layout()

        # 5. Handle automatic subfolder path creation safely
        save_path = os.path.join(save_filepath, f"{site}/{site}_l_Q_overall_comparison.png")
        # os.makedirs(parent_folder, exist_ok=True)

        # Save to disk
        plt.savefig(save_path, dpi=300)
        print(f"Successfully saved timeline distribution boxplot to: {save_path}")
        plt.close() # Free graphics engine RAM blocks immediately

class file_checker:
    
    # compare weather data files from Harmel and Umbraco Website
    def check_weather_files(file1: "str", file2: "str", df1: pd.DataFrame, df2: pd.DataFrame):
        # collect file name from path
        fn1 = os.path.basename(file1).split("/")[-1]
        fn2 = os.path.basename(file2).split("/")[-1]
        # check if weather dataframe from Harmel is equal to Umbraco Website dataframe
        if df1.equals(df2):
            print("Harmel: " + fn1 + " is identical to Umbraco: " + fn2)
            
        else:
            print("Harmel: " + fn2 + " is not identical to Umbraco: " + fn2)

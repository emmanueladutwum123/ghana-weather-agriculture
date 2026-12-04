* start_here.do: open the capstone analysis file in Stata.
* In Stata: File > Do... and pick this file, or type:
*     do "~/ghana-weather-agriculture/stata/start_here.do"

cd "~/ghana-weather-agriculture"
use "stata/data/capstone_area_2010_2019.dta", clear
xtset area_id crop_year_start

describe
* The source and full reference of any variable:
notes purchases_t
* Every source note in the file:  notes
* Look at the data:               browse

* regression.do: first-look regression for the capstone proposal.
* Effect of weather on cocoa production across COCOBOD's six cocoa areas,
* crop years 2010/11 to 2019/20 (60 observations).
* Emmanuel Adutwum, Economics Capstone, Soka University of America.
*
* Run in Stata: File > Do... and pick this file, or type
*     do "~/ghana-weather-agriculture/stata/regression.do"
*
* This is the exploratory model in the proposal (Section 3). The final
* model (lags, rainfall measure, controls) is to be agreed with
* Professor Mazumder before results are reported.

version 19
clear all
set more off
cd "~/ghana-weather-agriculture"

capture log close
log using "stata/regression_log.smcl", replace

* Data: sources of every variable are attached (type: notes)
use "stata/data/capstone_area_2010_2019.dta", clear
xtset area_id crop_year_start

* Variables in the model
describe ln_purchases gmet_rain_cal_mm dry_months_cy hdd30_cy
summarize ln_purchases gmet_rain_cal_mm dry_months_cy hdd30_cy

* Fixed-effects regression: each area compared with itself in other years.
* ln_purchases     log of COCOBOD cocoa purchases in the area
* gmet_rain_cal_mm annual rainfall, Ghana Meteorological Agency (MoFA)
* dry_months_cy    months with less than 100 mm of rain in the crop year
* hdd30_cy         heat degree days above 30 C in the crop year
xtreg ln_purchases gmet_rain_cal_mm dry_months_cy hdd30_cy, fe vce(cluster area_id)

* Store the result for tables later
estimates store fe_baseline

log close
translate "stata/regression_log.smcl" "stata/regression_log.pdf", replace

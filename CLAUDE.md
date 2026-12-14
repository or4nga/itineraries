# CLAUDE.md

## Git workflow

- Push changes directly to `main`. No feature branches or pull requests are needed for this repo.

## Weather forecasts

- `python3 scripts/update_forecast.py mighty5.html` refreshes the per-day weather pills (`<span class="wx" ...>`) from the National Weather Service (api.weather.gov). Days outside the NWS 7-day window are left untouched.

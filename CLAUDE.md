# CLAUDE.md

## Git workflow

- Push changes directly to `main`. No feature branches or pull requests are needed for this repo.

## Weather forecasts

- `python3 scripts/update_forecast.py mighty5.html` refreshes the per-day weather pills (`<span class="wx" ...>`) from the National Weather Service (api.weather.gov). Days outside the NWS 7-day window are left untouched.
- A GitHub Action (`.github/workflows/forecast.yml`) runs that script every day at 5:13 AM Central through Jan 2, 2027 and pushes any changes to `main`. It can also be run by hand from the repo's Actions tab ("Refresh weather forecasts" → Run workflow).

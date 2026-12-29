# How to raise your market value

A playful guide for footballers, built on [Transfermarkt](https://www.transfermarkt.com/) player valuations. It looks at how market value relates to position, league, club and manager.

## Method

- **Position:** mean value of the 500 most valuable players in the top five leagues in 2023, using each player's first valuation that year. Positions with fewer than 5 players are grey.
- **Position trends:** each position's share of the 500 most valuable players in the dataset, 2010–2023.
- **League, club and manager:** how quickly young players' value grew while they were there.
  - Players must be first valued there before age 21. Valuations up to age 24 count, and must span more than one year.
  - Growth is annualised for each player, and the chart shows the median. ×1.50 means a typical player's value was multiplied by 1.5 each year.
  - The minimum group is 10 players for leagues, 8 for managers and 6 for clubs, which are ranked separately by position.

## Limitations

- The results show associations, not causes. Some clubs and managers also attract better prospects.
- Many club and manager groups are small, so a few players can change the ranking. The charts show the number of players.
- Market values are Transfermarkt estimates, not transfer fees.
- The map has one shape for the UK, which shows the English league. The Scottish league is left out.

## Run it

From the repository root:

```sh
python3 -m pip install -r how_to_become_football_mvp/requirements.txt
cd how_to_become_football_mvp
python3 value_increase.py        # optional: recalculate the league, club and manager data
python3 export_static_charts.py  # create the charts for the site
python3 dashboard.py             # or run the original Dash app
```

The notebooks contain the original exploration and aren't needed to build the charts.

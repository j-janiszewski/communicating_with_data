# Communicating with Data

Can a president’s vocabulary reveal a different worldview? Do wastewater traces show a city’s weekly rhythm? Does a footballer’s market value depend on where and how they play?

This repository brings together three data storytelling projects made for the **Communicating with Data** course at the University of Coimbra in 2023–24.

## See the results

The finished portfolio and interactive charts are live on [GitHub Pages](https://j-janiszewski.github.io/communicating_with_data/).

## The projects

- **Political language** — paired word clouds compare words that only one of them used: Barack Obama in 2013 or Donald Trump in 2017, in their inaugural addresses.
- **Wastewater and the week** — interactive charts explore drug use patterns across European cities, including three that break the weekend pattern for MDMA.
- **Football market value** — Transfermarkt data powers charts about player positions, position trends, leagues, clubs, and managers. See its [method and limitations](how_to_become_football_mvp/README.md).

The course was led by Samuel Moniz. The project team was Jan Janiszewski, Nace Sever, and Diogo Fontes.

## Run the site locally

Chart HTML is generated from the Python scripts and source data, so it stays out of Git. From the repository root, install the chart dependencies and generate the charts:

```sh
python3 -m pip install -r how_to_become_football_mvp/requirements.txt
(cd drugs_consumption && python3 export_static_charts.py)
(cd how_to_become_football_mvp && python3 export_static_charts.py)
```

Then serve the site:

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>.

## Deployment

The workflow in `.github/workflows/deploy.yml` generates the charts and deploys the site to GitHub Pages when changes are pushed to `main`. You can also start it manually from the repository’s **Actions** tab. In **Settings → Pages**, set **Build and deployment → Source** to **GitHub Actions**.

# Communicating with Data

A static portfolio of three data storytelling projects created for the **Communicating with Data** course at the University of Coimbra during the 2023–24 academic year.

The landing page presents:

- **Visions in Contrast** — words unique to the inaugural speeches of Barack Obama and Donald Trump.
- **Weekly rhythms in wastewater** — drug consumption patterns across days of the week and European cities.
- **Footballers’ guide to becoming MVP** — interactive charts about player positions, leagues, clubs, and managers.

## Generate interactive charts

Generated chart HTML is kept out of Git. To build it locally, install the chart dependencies and run the export scripts from the repository root:

```sh
python3 -m pip install -r how_to_become_football_mvp/requirements.txt
(cd drugs_consumption && python3 weekly_eu_trends_plot.py && python3 mdma_outliers_plot.py && python3 export_static_charts.py)
(cd how_to_become_football_mvp && python3 export_static_charts.py)
```

## Preview locally

Generate the charts first, then run this from the repository root:

```sh
python3 -m http.server 8000
```

Open <http://localhost:8000>. The Pages workflow runs the same generation steps before staging the site, so pushes to `main` rebuild and deploy the charts with the page.

## Publish with GitHub Pages

The workflow in `.github/workflows/deploy.yml` stages the static site and deploys it to GitHub Pages whenever `main` is updated. It can also be started manually from the repository’s **Actions** tab.

To enable deployment, open **Settings → Pages** in the GitHub repository and set **Build and deployment → Source** to **GitHub Actions**. The site will then be available at <https://j-janiszewski.github.io/communicating_with_data/> after the first successful workflow run.

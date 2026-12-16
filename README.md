<h1 align="center">PackPro in Rivemont</h1>

<p align="center"><b>Four students, 150 clients and strong opinions about cardboard boxes.</b></p>

<p align="center">
  <img src="images/rivemont.gif" width="100%" alt="Animated map of Rivemont. Stage 1 opens stores S01, S03, S05 and S07. Clients then split into loyal and other clients, and Stage 2 opens S03, S05, S08 and S09, which captures 308 more units a week and saves 105,000 euros.">
</p>

<p align="center"><sub>These are the real plans from our notebooks. Boxes follow the streets because distance in Rivemont is counted block by block.</sub></p>

## The question

PackPro sells boxes, tape and labels to small businesses, and it wants to enter a city where it has no store. It has €1,100,000, 12 possible addresses and a list of 150 potential clients. **Where should it open, how big, and who will actually come?**

The catch is distance. Clients buy less when the store is far, but nobody knows how far it is until the store is chosen.

## What we found

**1. Open near the clients who would not travel.** Loyal clients cross the city for their boxes. The others stop buying when the store is far, so they should decide the addresses.

**2. The last euros buy very little.** In Stage 1, €735,000 already captures 97% of the demand that the full budget can reach.

**3. The best investment may be a question.** Knowing in advance who will join the loyalty programme would cut our average prediction error from 18.5 units a week to 7.1. No model we tried comes close to that.

## Two stages, two plans

| | Stage 1 | Stage 2 |
|---|---|---|
| Idea | One demand model for every client | One model for loyal clients, one for the others |
| Small stores | S01, S03, S05 | S03, S05, S08, S09 |
| Large stores | S07 | None |
| Opening cost | €1,095,000 | **€990,000** |
| Clients served | 138 of 150 | **146 of 150** |
| Units a week, judged with the Stage 2 predictions | 11,552 | **11,860** |

![Stores opened and clients served in both stages](images/stage_1_and_stage_2_plans.png)

## How it works

```mermaid
flowchart LR
    A["1,400 past clients"] --> B["Demand model"]
    C["150 clients × 12 sites"] --> B
    B --> D["1,800 demand predictions"]
    D --> E["Integer program"]
    F["Budget and store capacity"] --> E
    E --> G["Stores, formats and clients served"]
```

We cannot know the distance before choosing a store, but the 12 addresses are fixed. So we predict what every client would buy at every site, and Gurobi picks the best combination. Choosing a store for a client also chooses the distance, and the model stays linear.

## Look around

| Path | What you will find |
|---|---|
| [PackPro_Report.pdf](PackPro/Final_Submission/PackPro_Report.pdf) | The full story in six pages, with our advice to PackPro |
| [Stage_1.ipynb](PackPro/Final_Submission/Stage_1.ipynb) | Demand regression, optimisation model, first plan and budget analysis |
| [Stage_2.ipynb](PackPro/Final_Submission/Stage_2.ipynb) | Loyal and other clients, loyalty classifier, new plan and comparison |
| [First_Submission](PackPro/First_Submission) | The method we planned before writing any code |
| [data](PackPro/data) | Past clients, potential clients and candidate sites |
| [make_gif.py](images/make_gif.py) | The script that draws the animation from the Stage 2 notebook |

Each notebook runs on its own and starts with a clickable table of contents.

## Run it

With Python 3.11, from the root of the repository

```bash
pip install -r requirements.txt
jupyter notebook PackPro/Final_Submission
```

The free licence that comes with `gurobipy` is enough. It allows 2,000 variables and 2,000 constraints, and our model stays just below both limits. Each notebook runs in a few seconds.

## Team H

**Mia HALLAGE, Adriana RIZK, Toscane CESBRON-DARNAUD and Yassine ERRAJI**

Team project for *Decision Analytics in the AI Era*, taught by Professor Diego Delle Donne.

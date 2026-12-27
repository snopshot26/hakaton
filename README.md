![The bot evaluates two orange crates, moves two cells down the mint route and clears the blast.](docs/cover.gif)

# DatsJingleBang

**Can a unit clear two obstacles and still get out in time?** This Python bot plays a grid-based tournament game by scoring moves, searching for escape routes and coordinating teammates. It uses explicit rules and breadth-first search (BFS). You can replay the decision above without a game server or API key.

[Replay one turn](#replay-one-turn) · [Team strategy](#how-the-team-plans-a-turn) · [Development history](#how-the-bot-evolved)

## Replay one turn

From the repository root, use Python 3.11+ to set up an isolated environment. On Windows, activate it with `.venv\Scripts\Activate.ps1` in PowerShell.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m examples.one_turn
```

The [offline example](examples/one_turn.py) calls the same [planner](src/planner.py) as the game client. It builds a small arena fixture, evaluates one candidate and prints the path.

```text
tile=(4, 5) hits=2 score=30.0
route=(4, 5) -> (4, 6) -> (4, 7)
```

Run `python -m examples.one_turn --map` to append a close-up of the route. Read each `(x, y)` pair by finding the column across the top and the row down the left.

```text
y/x  3  4  5
  5  #  @  #
  6  .  *  .
  7  .  E  .
@ start  # crate  * step  E safe exit  . open
```

Follow column 4 from `@` to `E`. The unit must move through `*` before the blast reaches it. The exit is safe from this bomb in the offline arena.

| Decision | What the bot sees |
| --- | --- |
| **Count hits** | At `(4, 5)`, the radius-one cross reaches crates on the left and right. The vertical lane is open. |
| **Rank the tile** | Two hits are worth `1 + 2 = 3` game points. The planner multiplies that by ten. With no nearby teammates or reservations, the ranking score stays at **30**. |
| **Find an exit** | The first step down still lies inside the cross. BFS reaches `(4, 7)` on the second step, just beyond its reach. |

Try removing one obstacle in the example. The default scorer requires two hits, so the same tile now fails the first check. In a live match the bot can lower that threshold when it runs out of options.

## How the team plans a turn

1. **Observe once.** The [turn loop](src/bot.py) gives all ready units the same arena snapshot. [World memory](src/world.py) keeps track of known walls and obstacles while leaving unexplored cells open for search.
2. **Assign roles.** With six units alive, four farmers look for points and two scouts explore. At three or fewer, one unit becomes an anchor to prioritize survival.
3. **Avoid crowding.** The planner discounts targets near teammates and reserved cells. A unit can temporarily claim its destination and first step so the next unit can plan around it.
4. **Reconcile with the server.** The [reservation manager](src/reservations.py) keeps confirmed destinations for three ticks. Rejected commands release their claims, so a failed move does not block the team indefinitely.

The animation illustrates one local decision. In a changing arena, other units can move into the route. After repeated failed searches, the planner can also accept a risky target without a clear escape.

## How the bot evolved

- **19 Dec 2025 · `565a48a`** — The early implementation separated the [turn loop](core/tick.py), game state and tactical logic in `core/`.
- **20 Dec 2025 · `e9f09ba`** — The root entry point switched to `src/`, with separate modules for world memory, planning, move reservations and [request pacing](src/rate_limiter.py). The repository also retains a [separate implementation](bot/README.md) under `bot/`.

## Check the behavior

Run the offline suite for both implementations.

```sh
python -m pytest -q
```

The [planner tests](tests/test_planner.py) check that the unit can detour around a wall and rejects a tile enclosed on all four sides. The [coordination tests](tests/test_reservations.py) simulate a server asking the bot to slow down, then verify that planning resumes after the wait.

<details>
<summary>Optional tournament connection</summary>

For an authorized game server, supply `BASE_URL` and your own `API_KEY` or `API_TOKEN` through the process environment before running `python main.py`. The root entry point uses `X-Auth-Token` by default. Set `USE_BEARER=true` if the server expects Bearer authentication. [Example settings](.env.example) show the variable names. The program reads the process environment directly. Keep credentials outside the repository. The offline replay requires none of these settings.

</details>

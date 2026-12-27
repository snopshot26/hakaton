"""Replay the README's two-obstacle decision without a network client."""

import argparse

from src.models import ArenaState, Position
from src.planner import Planner
from src.world import WorldMemory


def render_map(obstacles: list[Position], route: list[Position]) -> str:
    """Show the smallest rectangle containing the crates and the full route."""
    cells = {p.to_tuple(): "#" for p in obstacles}
    cells.update({p.to_tuple(): "*" for p in route[1:-1]})
    cells[route[0].to_tuple()] = "@"
    cells[route[-1].to_tuple()] = "E"

    xs, ys = zip(*cells)
    columns = range(min(xs), max(xs) + 1)
    lines = ["y/x" + "".join(f"{x:3}" for x in columns)]
    for y in range(min(ys), max(ys) + 1):
        lines.append(f"{y:3}" + "".join(f"{cells.get((x, y), '.'):>3}" for x in columns))
    lines.append("@ start  # crate  * step  E safe exit  . open")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", action="store_true", help="show the escape route on an ASCII grid")
    args = parser.parse_args(argv)
    state = ArenaState(
        bombers=[], enemies=[], mobs=[], walls=[], bombs=[],
        obstacles=[Position(3, 5), Position(5, 5)],
        map_size=(20, 20), round_name="demo", raw_score=0, player_name="demo",
    )
    planner = Planner()
    memory = WorldMemory()
    origin = Position(4, 5)
    target = planner.score_bomb_tile(origin, state, memory)
    if target is None or target.escape_pos is None:
        raise RuntimeError("No escape found")
    path = planner.bfs_path(origin, target.escape_pos, state, memory)
    if not path:
        raise RuntimeError("No route to exit")
    print(f"tile={origin.to_tuple()} hits={target.obstacle_count} score={target.score:.1f}")
    route = [origin, *path]
    print("route=" + " -> ".join(str(p.to_tuple()) for p in route))
    if args.map:
        print(render_map(state.obstacles, route))


if __name__ == "__main__":
    main()

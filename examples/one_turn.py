"""Replay the README's two-obstacle decision without a network client."""

from src.models import ArenaState, Position
from src.planner import Planner
from src.world import WorldMemory


def main():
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
    print("route=" + " -> ".join(str(p.to_tuple()) for p in [origin, *path]))


if __name__ == "__main__":
    main()

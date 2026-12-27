import pytest

from src.models import Position, parse_arena_response
from src.planner import BomberRole, Planner
from src.world import WorldMemory


def arena(start, walls, boxes=(), mobs=()):
    state = parse_arena_response({
        "map_size": [5, 5],
        "bombers": [{"id": "P", "pos": start}],
        "arena": {"walls": walls, "obstacles": boxes},
        "mobs": mobs,
    })
    world = WorldMemory()
    world.update(state, 1)
    return state, world


def test_path_limit_counts_moves_including_last_step():
    state, world = arena((0, 2), [(2, y) for y in (1, 2, 3)])
    planner = Planner()
    start = state.bombers[0].pos
    goal = Position(4, 2)
    assert planner.bfs_path(start, start, state, world, max_length=0) == []
    assert planner.bfs_path(start, goal, state, world, max_length=7) is None
    path = planner.bfs_path(start, goal, state, world, max_length=8)
    assert path and len(path) == 8 and path[-1] == goal
    assert path == planner.bfs_path(start, goal, state, world, max_length=9)


@pytest.mark.parametrize("mob_pos", [(3, 2), (3, 3)])
@pytest.mark.parametrize("role", list(BomberRole))
def test_awake_mob_blocks_only_escape(mob_pos, role):
    state, world = arena(
        (2, 2), [(4, 2), (3, 1)], [(2, 1), (2, 3), (1, 2)],
        [{"id": "Z", "pos": mob_pos, "type": "patrol", "safe_time": 0}],
    )
    planner = Planner()
    bomber = state.bombers[0]
    planner.roles[bomber.id] = role
    exit_pos = Position(3, 3)
    assert planner.bfs_path(bomber.pos, exit_pos, state, world) is None
    assert planner.score_bomb_tile(bomber.pos, state, world, bomber.id) is None
    path, bomb = planner.plan_move(bomber, state, world, 1)
    assert bomb is None
    assert Position(*mob_pos) not in (path or [])

    # A sleeping mob leaves both steps accessible on this snapshot.
    state.mobs[0].safe_time = 1000
    planner = Planner()  # Clear reservations made on the first snapshot.
    target = planner.score_bomb_tile(bomber.pos, state, world, bomber.id)
    assert target and target.escape_pos == exit_pos and target.score == 78
    assert planner.bfs_path(bomber.pos, exit_pos, state, world) == [Position(3, 2), exit_pos]

from examples.one_turn import main, render_map
from src.models import Position


SUMMARY = (
    "tile=(4, 5) hits=2 score=30.0\n"
    "route=(4, 5) -> (4, 6) -> (4, 7)\n"
)


def test_default_replay(capsys):
    main([])
    assert capsys.readouterr().out == SUMMARY


def test_replay_with_map(capsys):
    main(["--map"])
    assert capsys.readouterr().out == SUMMARY + (
        "y/x  3  4  5\n"
        "  5  #  @  #\n"
        "  6  .  *  .\n"
        "  7  .  E  .\n"
        "@ start  # crate  * step  E safe exit  . open\n"
    )


def test_map_follows_a_turn_across_two_digit_coordinates():
    route = [Position(10, 9), Position(9, 9), Position(9, 10)]
    grid = render_map([Position(10, 10)], route)
    assert grid.splitlines()[:3] == ["y/x  9 10", "  9  *  @", " 10  E  #"]

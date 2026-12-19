import pytest

from src.board import Board, ROWS, COLS

DRAW_GAME = [0, 1, 5, 5, 0, 2, 3, 2, 0, 3, 4, 5, 3, 6, 4, 3, 5, 6, 2, 2, 2,
             2, 3, 0, 4, 1, 6, 1, 0, 4, 5, 0, 1, 1, 1, 4, 4, 3, 5, 6, 6, 6]


def play(moves):
    board = Board()
    for col in moves:
        board.make_move(col)
    return board


def test_initial_state():
    board = Board()
    assert board.player == 1
    assert board.winner == 0
    assert board.legal_moves() == list(range(COLS))


def test_disc_falls_to_bottom():
    board = play([3])
    assert board.grid[ROWS - 1, 3] == 1
    board.make_move(3)
    assert board.grid[ROWS - 2, 3] == 2


def test_horizontal_win():
    board = play([0, 0, 1, 1, 2, 2, 3])
    assert board.winner == 1


def test_vertical_win():
    board = play([0, 1, 0, 1, 0, 1, 0])
    assert board.winner == 1


def test_diagonal_win_up_right():
    board = play([0, 1, 1, 2, 2, 3, 2, 3, 3, 6, 3])
    assert board.winner == 1


def test_diagonal_win_up_left():
    board = play([6, 5, 5, 4, 4, 3, 4, 3, 3, 0, 3])
    assert board.winner == 1


def test_second_player_can_win():
    board = play([0, 1, 0, 1, 0, 1, 6, 1])
    assert board.winner == 2


def test_no_win_with_three():
    board = play([0, 0, 1, 1, 2])
    assert board.winner == 0


def test_full_column_rejected():
    board = play([0] * ROWS)
    assert 0 not in board.legal_moves()
    with pytest.raises(ValueError):
        board.make_move(0)


def test_undo_restores_state():
    board = play([0, 1, 0, 1, 0, 1])
    before = board.grid.copy()
    board.make_move(0)
    assert board.winner == 1
    board.undo_move()
    assert board.winner == 0
    assert board.player == 1
    assert (board.grid == before).all()
    assert board.heights[0] == 3


def test_is_winning_move_does_not_change_board():
    board = play([0, 1, 0, 1, 0, 1])
    before = board.grid.copy()
    assert board.is_winning_move(0)
    assert not board.is_winning_move(2)
    assert (board.grid == before).all()


def test_draw_game():
    board = play(DRAW_GAME)
    assert board.is_full()
    assert board.winner == 0
    assert board.is_terminal()


def test_copy_is_independent():
    board = play([3])
    clone = board.copy()
    clone.make_move(4)
    assert board.heights[4] == 0
    assert len(board.history) == 1


def test_ordered_moves_start_at_center():
    assert Board().ordered_moves()[0] == 3

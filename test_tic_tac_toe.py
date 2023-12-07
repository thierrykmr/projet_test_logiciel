import pytest
from tkinter import Tk, Event
from unittest.mock import patch
import importlib
import numpy as np
tic_tac_toe = importlib.import_module('Tic-Tac-Toe.main')


@pytest.fixture
def game_instance():
    game = tic_tac_toe.Tic_Tac_Toe()
    yield game

def test_initialize_board(game_instance):
    assert isinstance(game_instance.window, Tk)
    assert game_instance.player_X_turns
    assert not game_instance.reset_board
    assert not game_instance.gameover
    assert not game_instance.tie
    assert not game_instance.X_wins
    assert not game_instance.O_wins
    assert game_instance.X_score == 0
    assert game_instance.O_score == 0
    assert game_instance.tie_score == 0

def test_convert_logical_to_grid_position(game_instance):
    # Create an instance of Tic_Tac_Toe
    logical_position = (1, 1)
    grid_position = game_instance.convert_logical_to_grid_position(logical_position)
    # Compare each element of the grid_position array separately
    assert (grid_position[0], grid_position[1]) == (300, 300)
    
def test_convert_grid_to_logicals_position(game_instance):
    grid_position = [300, 300]
    logical_position = game_instance.convert_grid_to_logical_position(grid_position)
    assert (logical_position[0], logical_position[1]) == (1, 1)

def test_convert_grid_to_logicals_position_with_error(game_instance):
    grid_position = [400, 400]
    logical_position = game_instance.convert_grid_to_logical_position(grid_position)
    assert (logical_position[0], logical_position[1]) == (1, 1)

def test_is_grid_occupied(game_instance):
    logical_position = (1, 1)
    assert not game_instance.is_grid_occupied(logical_position)
    game_instance.board_status[1][1] = -1
    assert game_instance.is_grid_occupied(logical_position)

def test_is_winner(game_instance):
    game_instance.board_status = np.array([[-1, -1, -1], [0, 0, 0], [0, 0, 0]])
    assert game_instance.is_winner('X')
    assert not game_instance.is_winner('O')

def test_is_tie(game_instance):
    game_instance.board_status = np.array([[-1, 1, -1], [-1, 1, 1], [1, -1, 1]])
    assert game_instance.is_tie()


def test_is_gameover(game_instance):
    game_instance.board_status = np.array([[-1, -1, -1], [0, 0, 0], [0, 0, 0]])
    assert game_instance.is_gameover()
    assert game_instance.X_wins
    assert not game_instance.O_wins
    assert not game_instance.tie

def test_click_player_X_turn(game_instance):
    event = Event()
    event.x, event.y = 350, 350  # Provide valid coordinates for the click
    game_instance.player_X_turns = True
    game_instance.is_gameover = lambda: False

    initial_board_status = game_instance.board_status.copy()

    game_instance.click(event)

    # Check that the board_status was updated correctly
    assert not np.array_equal(game_instance.board_status, initial_board_status)

    # Check that the player_X_turns is toggled
    assert not game_instance.player_X_turns

def test_click_player_O_turn(game_instance):
    event = Event()
    event.x, event.y = 350, 350  # Provide valid coordinates for the click
    game_instance.player_X_turns = False
    game_instance.is_gameover = lambda: False

    initial_board_status = game_instance.board_status.copy()

    game_instance.click(event)

    # Check that the board_status was updated correctly
    assert not np.array_equal(game_instance.board_status, initial_board_status)

    # Check that the player_X_turns is toggled
    assert game_instance.player_X_turns

def test_click_occupied_grid(game_instance):
    event = Event()
    event.x, event.y = 350, 350  # Provide valid coordinates for the click
    game_instance.is_gameover = lambda: False
    game_instance.is_grid_occupied = lambda x: True  # Mock occupied grid

    initial_board_status = game_instance.board_status.copy()

    game_instance.click(event)

    # Check that the board_status was not updated
    assert np.array_equal(game_instance.board_status, initial_board_status)

    # Check that the player_X_turns is not toggled
    assert game_instance.player_X_turns is True  # Assuming player_X_turns starts as True

def test_click_reset_board(game_instance):
    event = Event()
    event.x, event.y = 350, 350  # Provide valid coordinates for the click
    game_instance.reset_board = True

    initial_board_status = game_instance.board_status.copy()

    game_instance.click(event)

    # Check that the board_status was not updated
    assert np.array_equal(game_instance.board_status, initial_board_status)

    # Check that the reset_board is False after clicking
    assert game_instance.reset_board is False
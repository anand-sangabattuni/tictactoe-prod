from app import app, get_best_move

def test_health_endpoint():
    client = app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "healthy"}

def test_easy_bot_returns_valid_empty_index():
    board = ["X", "O", "X", "", "O", "", "X", "", ""]
    move = get_best_move(board, bot_mark="O", difficulty="easy")
    assert move in (3, 5, 7, 8)

def test_medium_bot_blocks_and_wins():
    board_block = ["X", "X", "", "", "O", "", "", "", ""]
    assert get_best_move(board_block, bot_mark="O", difficulty="medium") == 2

    board_win = ["O", "X", "X", "O", "", "", "", "", ""]
    assert get_best_move(board_win, bot_mark="O", difficulty="medium") == 6

def test_impossible_bot_prevents_opposite_corner_fork():
    # Classic trap: X takes opposite corners (0 and 8), O has center (4).
    # Medium bot wrongly takes corner (2) allowing X to fork; Impossible must take an edge (1, 3, 5, or 7).
    board = ["X", "", "", "", "O", "", "", "", "X"]
    move = get_best_move(board, bot_mark="O", difficulty="impossible")
    assert move in (1, 3, 5, 7)

from app import app, get_best_move

def test_health_endpoint():
    client = app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "healthy"}

def test_bot_blocks_player_win():
    # Player X has top row (0 and 1); Bot O must block at index 2
    board = ["X", "X", "", "", "O", "", "", "", ""]
    assert get_best_move(board) == 2

def test_bot_takes_winning_move():
    # Bot O has left column (0 and 3); Bot O must win at index 6
    board = ["O", "X", "X", "O", "", "", "", "", ""]
    assert get_best_move(board) == 6

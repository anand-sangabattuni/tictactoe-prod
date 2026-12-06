from app import app, get_best_move

def test_health_endpoint():
    client = app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "healthy"}

def test_bot_blocks_player_win():
    board = ["X", "X", "", "", "O", "", "", "", ""]
    assert get_best_move(board, bot_mark="O") == 2

def test_bot_takes_winning_move_as_o():
    board = ["O", "X", "X", "O", "", "", "", "", ""]
    assert get_best_move(board, bot_mark="O") == 6

def test_bot_takes_winning_move_as_x():
    board = ["X", "O", "O", "X", "", "", "", "", ""]
    assert get_best_move(board, bot_mark="X") == 6

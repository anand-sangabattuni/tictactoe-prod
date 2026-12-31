import random
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

WINS = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6)
)

PRIORITY_MOVES = (4, 0, 2, 6, 8, 1, 3, 5, 7)

def check_winner(board):
    for a, b, c in WINS:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None

def minimax(board, is_maximizing, bot_mark, player_mark):
    winner = check_winner(board)
    if winner == bot_mark:
        return 10
    if winner == player_mark:
        return -10
    if "" not in board:
        return 0

    if is_maximizing:
        best_score = -100
        for i in range(9):
            if board[i] == "":
                board[i] = bot_mark
                score = minimax(board, False, bot_mark, player_mark)
                board[i] = ""
                best_score = max(score, best_score)
        return best_score
    else:
        best_score = 100
        for i in range(9):
            if board[i] == "":
                board[i] = player_mark
                score = minimax(board, True, bot_mark, player_mark)
                board[i] = ""
                best_score = min(score, best_score)
        return best_score

def get_best_move(board, bot_mark="O", difficulty="impossible"):
    empty_cells = [i for i, val in enumerate(board) if val == ""]
    if not empty_cells:
        return None

    player_mark = "X" if bot_mark == "O" else "O"

    # EASY: Pure random move
    if difficulty == "easy":
        return random.choice(empty_cells)

    # MEDIUM: Heuristic (win, block, center/corners — beatable with forks)
    if difficulty == "medium":
        for a, b, c in WINS:
            line = (board[a], board[b], board[c])
            if line.count(bot_mark) == 2 and line.count("") == 1:
                return (a, b, c)[line.index("")]
        for a, b, c in WINS:
            line = (board[a], board[b], board[c])
            if line.count(player_mark) == 2 and line.count("") == 1:
                return (a, b, c)[line.index("")]
        for idx in PRIORITY_MOVES:
            if board[idx] == "":
                return idx
        return empty_cells[0]

    # IMPOSSIBLE: Full Minimax search (unbeatable)
    if len(empty_cells) == 9:
        return 4

    best_score = -100
    best_move = empty_cells[0]
    board_copy = list(board)
    for idx in empty_cells:
        board_copy[idx] = bot_mark
        score = minimax(board_copy, False, bot_mark, player_mark)
        board_copy[idx] = ""
        if score > best_score:
            best_score = score
            best_move = idx
    return best_move

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>jimbilipippi games - X's and O's</title>
  <style>
    body { font-family: sans-serif; text-align: center; margin-top: 40px; background: #1e1e2e; color: #fff; }
    .controls { margin-bottom: 15px; display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }
    select, button.reset { padding: 10px 16px; font-size: 1rem; cursor: pointer; border-radius: 6px; border: none; font-weight: bold; }
    select { background: #313244; color: #cdd6f4; }
    select:disabled { opacity: 0.5; cursor: not-allowed; }
    button.reset { background: #89b4fa; color: #11111b; }
    .board-wrapper { position: relative; width: 316px; height: 316px; margin: 20px auto; }
    .board { display: grid; grid-template-columns: repeat(3, 100px); gap: 8px; }
    .cell { width: 100px; height: 100px; font-size: 2.5rem; font-weight: bold; cursor: pointer; background: #313244; color: #cdd6f4; border: none; border-radius: 8px; transition: background 0.2s; }
    .cell:hover { background: #45475a; }
    .cell.winner { background: #45475a; color: #a6e3a1; }
    .strike-line {
      position: absolute;
      background: #f38ba8;
      height: 8px;
      border-radius: 4px;
      transform-origin: left center;
      pointer-events: none;
      display: none;
      box-shadow: 0 0 10px rgba(243, 139, 168, 0.7);
      transition: width 0.25s ease-out;
    }
  </style>
</head>
<body>
  <div style="color:#a6e3a1;font-weight:bold;letter-spacing:2px;text-transform:uppercase;margin-bottom:6px;">jimbilipippi games</div>
  <h1>X's and O's</h1>
  <div class="controls">
    <select id="mode" onchange="resetGame()">
      <option value="bot">Play vs Bot</option>
      <option value="pvp">2 Players (Local)</option>
    </select>
    <select id="difficulty" onchange="resetGame()">
      <option value="easy">Easy</option>
      <option value="medium" selected>Medium</option>
      <option value="impossible">Impossible</option>
    </select>
    <select id="playerSide" onchange="resetGame()">
      <option value="X">Play as X (Go First)</option>
      <option value="O">Play as O (Go Second)</option>
    </select>
    <button class="reset" onclick="resetGame()">Restart Game</button>
  </div>
  <h2 id="status">Player X's Turn</h2>
  <div class="board-wrapper">
    <div class="board" id="board"></div>
    <div class="strike-line" id="strikeLine"></div>
  </div>

  <script>
    let board = Array(9).fill("");
    let turn = "X";
    let active = true;
    let thinking = false;
    let winningCombo = [];
    const wins = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];

    function getCellCenter(idx) {
      const row = Math.floor(idx / 3);
      const col = idx % 3;
      return { x: col * 108 + 50, y: row * 108 + 50 };
    }

    function drawStrikeLine(combo) {
      const start = getCellCenter(combo[0]);
      const end = getCellCenter(combo[2]);
      const dx = end.x - start.x;
      const dy = end.y - start.y;
      const length = Math.hypot(dx, dy) + 36;
      const angle = Math.atan2(dy, dx) * (180 / Math.PI);
      const offsetX = (dx / Math.hypot(dx, dy)) * 18;
      const offsetY = (dy / Math.hypot(dx, dy)) * 18;

      const line = document.getElementById("strikeLine");
      line.style.left = `${start.x - offsetX}px`;
      line.style.top = `${start.y - offsetY - 4}px`;
      line.style.transform = `rotate(${angle}deg)`;
      line.style.width = "0px";
      line.style.display = "block";
      requestAnimationFrame(() => {
        line.style.width = `${length}px`;
      });
    }

    function render() {
      const el = document.getElementById("board");
      el.innerHTML = "";
      board.forEach((val, i) => {
        const btn = document.createElement("button");
        btn.className = "cell" + (winningCombo.includes(i) ? " winner" : "");
        btn.innerText = val;
        btn.onclick = () => move(i);
        el.appendChild(btn);
      });
    }

    function checkState() {
      const matched = wins.find(w => w.every(idx => board[idx] === turn));
      if (matched) {
        winningCombo = matched;
        render();
        drawStrikeLine(matched);
        document.getElementById("status").innerText = `Player ${turn} Wins!`;
        active = false;
        return true;
      }
      if (!board.includes("")) {
        document.getElementById("status").innerText = "It's a Draw!";
        active = false;
        return true;
      }
      return false;
    }

    async function triggerBotMove(botMark) {
      thinking = true;
      const difficulty = document.getElementById("difficulty").value;
      document.getElementById("status").innerText = `Bot (${botMark}) is thinking...`;
      const res = await fetch("/api/bot-move", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ board, bot_mark: botMark, difficulty })
      });
      const data = await res.json();
      thinking = false;
      if (data.move !== null && active) {
        board[data.move] = botMark;
        render();
        if (checkState()) return;
        turn = botMark === "X" ? "O" : "X";
        document.getElementById("status").innerText = `Player ${turn}'s Turn`;
      }
    }

    async function move(i) {
      if (!active || thinking || board[i]) return;
      board[i] = turn;
      render();
      if (checkState()) return;

      turn = turn === "X" ? "O" : "X";
      const mode = document.getElementById("mode").value;
      const playerSide = document.getElementById("playerSide").value;
      const botSide = playerSide === "X" ? "O" : "X";

      if (mode === "bot" && turn === botSide) {
        await triggerBotMove(botSide);
      } else {
        document.getElementById("status").innerText = `Player ${turn}'s Turn`;
      }
    }

    async function resetGame() {
      board = Array(9).fill("");
      turn = "X";
      active = true;
      thinking = false;
      winningCombo = [];
      const line = document.getElementById("strikeLine");
      line.style.display = "none";
      line.style.width = "0px";

      const mode = document.getElementById("mode").value;
      const playerSide = document.getElementById("playerSide").value;
      const isPvp = (mode === "pvp");
      document.getElementById("playerSide").disabled = isPvp;
      document.getElementById("difficulty").disabled = isPvp;
      document.getElementById("status").innerText = "Player X's Turn";
      render();

      if (mode === "bot" && playerSide === "O") {
        await triggerBotMove("X");
      }
    }
    resetGame();
  </script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/health")
def health():
    return {"status": "healthy"}, 200

@app.route("/api/bot-move", methods=["POST"])
def bot_move():
    data = request.get_json() or {}
    board = data.get("board", [""] * 9)
    bot_mark = data.get("bot_mark", "O")
    difficulty = data.get("difficulty", "impossible")
    return jsonify({"move": get_best_move(board, bot_mark, difficulty)})

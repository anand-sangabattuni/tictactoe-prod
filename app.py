from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

WINS = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6)
)

PRIORITY_MOVES = (4, 0, 2, 6, 8, 1, 3, 5, 7)

def get_best_move(board):
    # 1. Win if possible (Bot is 'O')
    for a, b, c in WINS:
        line = (board[a], board[b], board[c])
        if line.count("O") == 2 and line.count("") == 1:
            return (a, b, c)[line.index("")]
    # 2. Block player 'X' from winning
    for a, b, c in WINS:
        line = (board[a], board[b], board[c])
        if line.count("X") == 2 and line.count("") == 1:
            return (a, b, c)[line.index("")]
    # 3. Take center, then corners, then edges
    for idx in PRIORITY_MOVES:
        if board[idx] == "":
            return idx
    return None

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>X's and O's (vs Bot)</title>
  <style>
    body { font-family: sans-serif; text-align: center; margin-top: 40px; background: #1e1e2e; color: #fff; }
    .controls { margin-bottom: 15px; }
    select, button.reset { padding: 10px 16px; font-size: 1rem; cursor: pointer; border-radius: 6px; border: none; font-weight: bold; }
    select { background: #313244; color: #cdd6f4; margin-right: 10px; }
    button.reset { background: #89b4fa; color: #11111b; }
    .board { display: grid; grid-template-columns: repeat(3, 100px); gap: 8px; justify-content: center; margin: 20px auto; }
    .cell { width: 100px; height: 100px; font-size: 2.5rem; font-weight: bold; cursor: pointer; background: #313244; color: #cdd6f4; border: none; border-radius: 8px; }
    .cell:hover { background: #45475a; }
  </style>
</head>
<body>
  <h1>X's and O's (v2.0 - Bot Edition)</h1>
  <div class="controls">
    <select id="mode" onchange="resetGame()">
      <option value="bot">Play vs Smart Bot</option>
      <option value="pvp">2 Players (Local)</option>
    </select>
    <button class="reset" onclick="resetGame()">Restart Game</button>
  </div>
  <h2 id="status">Player X's Turn</h2>
  <div class="board" id="board"></div>

  <script>
    let board = Array(9).fill("");
    let turn = "X";
    let active = true;
    let thinking = false;
    const wins = [[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]];

    function render() {
      const el = document.getElementById("board");
      el.innerHTML = "";
      board.forEach((val, i) => {
        const btn = document.createElement("button");
        btn.className = "cell";
        btn.innerText = val;
        btn.onclick = () => move(i);
        el.appendChild(btn);
      });
    }

    function checkState() {
      if (wins.some(w => w.every(idx => board[idx] === turn))) {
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

    async function move(i) {
      if (!active || thinking || board[i]) return;
      board[i] = turn;
      render();
      if (checkState()) return;

      turn = turn === "X" ? "O" : "X";
      const mode = document.getElementById("mode").value;

      if (mode === "bot" && turn === "O") {
        thinking = true;
        document.getElementById("status").innerText = "Bot is thinking...";
        const res = await fetch("/api/bot-move", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ board })
        });
        const data = await res.json();
        thinking = false;
        if (data.move !== null && active) {
          board[data.move] = "O";
          render();
          if (checkState()) return;
          turn = "X";
          document.getElementById("status").innerText = "Player X's Turn";
        }
      } else {
        document.getElementById("status").innerText = `Player ${turn}'s Turn`;
      }
    }

    function resetGame() {
      board = Array(9).fill("");
      turn = "X";
      active = true;
      thinking = false;
      document.getElementById("status").innerText = "Player X's Turn";
      render();
    }
    render();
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
    return jsonify({"move": get_best_move(board)})

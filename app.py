from flask import Flask, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>X's and O's (Production)</title>
  <style>
    body { font-family: sans-serif; text-align: center; margin-top: 50px; background: #1e1e2e; color: #fff; }
    .board { display: grid; grid-template-columns: repeat(3, 100px); gap: 8px; justify-content: center; margin: 20px auto; }
    .cell { width: 100px; height: 100px; font-size: 2.5rem; font-weight: bold; cursor: pointer; background: #313244; color: #cdd6f4; border: none; border-radius: 8px; }
    .cell:hover { background: #45475a; }
    button.reset { padding: 10px 20px; font-size: 1rem; cursor: pointer; border-radius: 6px; border: none; background: #89b4fa; color: #11111b; font-weight: bold; }
  </style>
</head>
<body>
  <h1>X's and O's</h1>
  <h2 id="status">Player X's Turn</h2>
  <div class="board" id="board"></div>
  <button class="reset" onclick="resetGame()">Restart Game</button>

  <script>
    let board = Array(9).fill("");
    let turn = "X";
    let active = true;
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

    function move(i) {
      if (!active || board[i]) return;
      board[i] = turn;
      if (wins.some(w => w.every(idx => board[idx] === turn))) {
        document.getElementById("status").innerText = `Player ${turn} Wins!`;
        active = false;
      } else if (!board.includes("")) {
        document.getElementById("status").innerText = "It's a Draw!";
        active = false;
      } else {
        turn = turn === "X" ? "O" : "X";
        document.getElementById("status").innerText = `Player ${turn}'s Turn`;
      }
      render();
    }

    function resetGame() {
      board = Array(9).fill("");
      turn = "X";
      active = true;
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

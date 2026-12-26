import subprocess
import os, sys

def run_tournament(path1, path2, round = 100):
    wins = [0, 0]
    print(path1, path2)
    for _ in range(round):
        result = subprocess.run(
                ["dune", "exec", "Liar-Dice","--", "-player-cnt", "2", "-dice-cnt", "1",  "-player-paths", path1, "-player-paths", path2],
                # stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, capture_output=True
                )
        op = result.stdout.split('\n')[0][7]
        if op == '1': wins[0] += 1
        else: wins[1] += 1

    print(wins)
    return wins

run_tournament("./bots/simple_bot.py", "./train/train_bot.py", 100)
# run_tournament("./train/train_bot.py", "./bots/simple_bot.py", 100)

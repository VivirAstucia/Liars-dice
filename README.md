# Liar-Dice (Wild-face variant) + CFR+

> n Players are given k die each, and then they have to bet things like there are atleast qty of this face, with progressive bids must have higher face with same quantity or higher quantity. Each player must either raise the previous bid or call it. Game ends when a player calls the previous bid, and then if the previous bid is true that is there are atleast qty of that face, then the caller loses, else the previous bidder loses. One die is taken from the losing player and the next round starts. The game ends when only one player has any die left.

> *Wild-face variant-* Ones are wild. I.e., when calculating quantity of any other face than one, ones can be counted as that other face too. Eg- qty_wild_five = qty_five + qty_one

This is a simple modular and functional implementation of this game in OCaml. Designed to run in the terminal, this game is turn-based or can be played vs bots.

Moreover, this project also contains a bot that is trained using Counterfactual Regret Minimization (CFR) algorithm.

> CFR : Counterfactual Regret Minimization is a popular algorithm for solving imperfect information zero-sum games. In training, it keeps track of the regret of not taking an action in a state and uses that to update the strategy. Over time, this converges to a Nash equilibrium strategy. There are CFR for the following games in `trials/` *Rock Paper Scissors* (strategy convergest to 1/3, 1/3, 1/3)
- *Kuhn Poker-* CFR with chance sampling. Each itererations samples a deal and traverses the game tree accumulating regrets and updating strategies. Over iterations, the cummulative strategy converges towards Nash Equilibrium as verified by NashConv.
 > *NashConv* : it is sum of value of each player's best response(found by traversing the game tree) to the current strategy minus the value of the current strategy. It is always non-negative and is zero at the Nash Equilibrium.

## Usage

`dune exec Liar-Dice -- -player-paths <player1> -player-paths <player2>`

Flags:
- `-seed <int>`: (random if not passed)
- `-player-cnt <int>`: Number of players (default 2)
- `-player-paths <string>`: Path to player executable
- `-dice-cnt <int>`: Number of dice per player (default 1)

Example usage:
`dune exec Liar-Dice -- -player-paths ./player1 -player-paths ./player2 -dice-cnt 2`

> NOTE: Exactly `-player-cnt` number of `-player-paths` must be provided.

Provided bots:
- `bin/human_bot.py`: Takes input from terminal each turn
- `bin/random_bot.py`: Randomly does one of the valid actions
- `bin/simple_bot.py`: Simple hueristic bot, that plays safe

### CFR Bot
Train with
`python3 train/train_bot.py`

This will generate a `train/weights.json` file which the train_bot.py will use to play the game.

- `train/train_bot.py`: A bot trained using CFR

## Development

### File Structure
```
Liar-Dice/
├── bin/
│   └── main.ml            # Parses CLI args, runs the game loop
├── lib/                   # Core game logic (OCaml library)
│   ├── die.ml             # A single die face; ones are wild per the variant
│   ├── hand.ml            # A player's dice roll
│   ├── bid.ml             # A bid (face, quantity) and its ordering for progressive raises
│   ├── move.ml            # A player's action: raise a bid or call (challenge) it
│   ├── rules.ml           # Pure rules: valid moves, bid truth check with wild ones, winner
│   ├── game.ml            # Round/game loop: bidding turns, call resolution, die loss
│   ├── player.ml          # Player interface: spawning and talking to external bot processes
│   └── player_status.ml   # Player lifecycle state (alive / out of dice)
├── test/
│   └── test_Liar_Dice.ml  # Unit tests for the lib
├── bots/                  # Python player programs, one per `-player-paths`
│   ├── human_bot.py       # Interactive terminal bot
│   ├── random_bot.py      # Uniformly random valid move
│   ├── simple_bot.py      # Heuristic safe-play bot
│   └── tools.py           # Shared bot helpers (game protocol, state tracking)
├── train/                 # CFR training for the Liar-Dice bot
│   ├── train.py           # CFR trainer: game tree, regret tracking, average strategy output
│   ├── tools.py           # Shared training helpers (regret matching, tree utilities)
│   ├── train_bot.py       # CLI: runs training, saves weights.json, acts as the CFR bot│   └── weights.json       # Trained average strategy loaded at play time└── trials/                # Self-contained CFR experiments on simpler games├── rps.py             # Rock-Paper-Scissors CFR, converges to (1/3, 1/3, 1/3)
    ├── kuhn_poker.py      # Kuhn poker CFR with chance sampling + NashConv check
    └── *.png              # Convergence plots produced by the above
```

## Progrression
### 1. Implemented the game logic and rules in OCaml
    - Each component gets its own module and type - `Die.t`, `Hand.t`, `Bid.t`, `Move.t`, `Player.t`, `PlayerStatus.t`
    - Added easily changable variant and evaluation logic to `rules.ml`
    - `game.ml` contains the game loop
    - `player.ml` handles spawning and communicating with external bot processes using unix pipes through an `in_channel` and `out_channel` to handle line based communication with bots.
    - `main.ml` parses CLI args and runs the game loop

### 2. Implemented a random bot and human_bot to test the logic and communication with external processes.

### 3. Counterfactual Regret Minimization (CFR)
I am new to this algorithm and was learning how this can be used to train bots for imperfect information zero-sum games.
#### Rock Paper Scissors
- Implemented game_enging and a CFR trainer for Rock Paper Scissors in `trials/rps.py` keeping the code modular and reusable for other games.
- Tested and plotted convergence of the strategy to (1/3, 1/3, 1/3) using numpy and matplotlib.
    - There can be a lot of variance in the convergence of the strategy, also since the cumm_strategy is path dependent, i.e., updates are self refrential. So the rate of convergence can have a lot of variation over different runs.
- Finally used NashConv to verify that the strategy converges to Nash Equilibrium and plotted it as well.

#### Kuhn Poker
- Implemented game_engine and a CFR trainer for Kuhn Poker in `trials/kuhn_poker.py` keeping the code modular.
- Since Kuhn Poker has sequential moves and chance events, we need to sample deals and traverse the game tree to accumulate regrets and update strategies.
- For faster training we could have pre-computed the game tree, but since this game was not the main focus and Kuhn_Poker is a small game, I implemented the traversal tracking game history as a tuple and using it in hash_map to store the regrets and strategies.
- Tested and plotted convergence of the strategy to Nash Equilibrium using NashConv.
- Vanilla CFR can be slow to converge. So we use an updated strategy called CFR+. CFR+ is a variant of CFR that used 
    - Linear averaging of the strategy, as the iterations progress, we get better estimates of the strategy and by assigning them more weights, we can converge faster.
    - Positive regret matching, i.e., we only consider positive regrets for updating the strategy. This is because negative regrets indicate that the action is worse than the current strategy and hence should not be considered for updating the strategy.
    - Alternating updates, i.e., we update the strategy for one player at a time, instead of updating both players at the same time. This can lead to faster convergence as this greatly reduces the game tree size and hence the number of iterations required to converge but it can also lead to oscillations in the strategy.
![Kuhn Poker NashConv](trials/kuhn_poker_nash_conv.png)  
*CFR vs CFR+ on 60 seconds*  
- Here CFR converges with approximately O(1/sqrt(n)) and CFR+ converges with approximately O(1/n) as expected.
- Again verified nash equilibrium by checking the game value of the best response i.e., first player's expected value is approximately -1/18 and hence second player's value is approximately 1/18.


#### Liar-Dice
- Prototyped a state based game engine and then both CFR and CFR+ trainers for Liar-Dice in `train/train.py`.
![Liar-Dice NashConv](train/convergence_rate.png)  
*Full-tree CFR+ gives best result in 120 seconds in python*


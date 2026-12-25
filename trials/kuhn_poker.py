import random
import numpy
from collections import defaultdict
from itertools import permutations, product
from matplotlib import pyplot as plt

JACK = 0
QUEEN = 1
KING = 2
DECK = [JACK, QUEEN, KING]

PASS = 3
CALL = 4

def get_player_action(player_strategy:list[float]):
    x = random.random()
    if x < player_strategy[0]: return 3
    return 4

def get_player_strategy(player_regret:list[float]):
    pos_regret = [max(v, 0) for v in player_regret]
    if (tot_pos_regret := sum(pos_regret)) > 0:
        return [v / tot_pos_regret for v in pos_regret]
    return [0.5, 0.5]

def get_result(hand, history, player):
    if len(history)<=1: return 0

    multiplier = 1 if player == 0 else -1
    higher = 1 if hand[0] > hand[1] else -1
    if history[-1] == history[-2]:
        if history[-1] == CALL:
            return 2*multiplier*higher

        if history[-1] == PASS:
            return multiplier*higher

    if history[-2] == CALL and history[-1] == PASS:
        return 1 if player == len(history)%2 else -1

    return 0

def train(iterations, on_step = None):
    cumm_regret = defaultdict(lambda: [0, 0])
    cumm_strategy = defaultdict(lambda: [0, 0])

    for t in range(iterations):
        random.shuffle(DECK)
        hand = DECK[:2]
        history = ()

        def cfr(history, player, pi=[1,1]):
            view = (hand[player], *history)
            if (result := get_result(hand, history, player)):
                return result

            player_strategy = get_player_strategy(cumm_regret[view])
            for action in [PASS, CALL]:
                cumm_strategy[view][action-3] += pi[player]*player_strategy[action-3]
            player_action = get_player_action(player_strategy)

            action_payoffs = [0, 0]
            for action in [PASS, CALL]:
                new_history = (*history, action)
                new_pi = pi.copy(); new_pi[player] *= player_strategy[action-3]
                action_payoffs[action-3] = -cfr(new_history, player^1, new_pi)

            strategy_payoff = sum(x*y for x, y in zip(player_strategy, action_payoffs))
            for action in [PASS, CALL]:
                new_history = (*history, action)
                cumm_regret[view][action-3] += pi[player^1]*(action_payoffs[action-3] - strategy_payoff)

            return strategy_payoff

        cfr(history, 0)
        if on_step is not None: on_step(t, cumm_strategy)
        if t%1000 == 0: print(t)
        # print(t)

    return dict(cumm_strategy)

def game(computer, human_no):
    random.shuffle(DECK)
    hand = DECK[:2]
    history = ()
    curr_player = 0

    while True:
        view = (hand[curr_player], *history)
        if curr_player == human_no:
            print(f"{view=}")
            move = int(input("Enter move (4 for call, 3 for pass): "))
            assert move in [3, 4]

            history = (*history, move)

        else:
            player_strategy = get_player_strategy(computer[view])
            move = get_player_action(player_strategy)
            history = (*history, move)

        if (result := get_result(hand, history, curr_player)):
            result *= 1 if curr_player == 0 else -1
            print(f"{hand=}, {history=}")
            print(f"Player0: {result}, Player1: {-result}")
            break
        curr_player ^= 1

def nash_conv(cumm_strategy):
    deals = tuple(permutations(DECK, 2))

    def dfs(hand, history, player, br_player, policy):
        if (result := get_result(hand, history, player)):
            return result

        view = (hand[player], *history)
        if player == br_player:
            return -dfs(hand, (*history, policy[view]), player^1, br_player, policy)

        strategy = get_player_strategy(cumm_strategy.get(view, [0, 0]))
        return -sum(
            probability * dfs(hand, (*history, action), player^1, br_player, policy)
            for action, probability in zip((PASS, CALL), strategy)
        )

    def best_response(br_player, histories):
        views = [(card, *history) for card in DECK for history in histories]
        sign = 1 if br_player == 0 else -1
        best = float('-inf')
        for actions in product((PASS, CALL), repeat=len(views)):
            policy = dict(zip(views, actions))
            value = sign * sum(dfs(hand, (), 0, br_player, policy) for hand in deals)
            best = max(best, value)
        return best / len(deals)

    return best_response(0, ((), (PASS, CALL))) + best_response(1, ((PASS,), (CALL,)))

def game_value(cumm_strategy):
    deals = tuple(permutations(DECK, 2))

    def dfs(hand, history, player, policy):
        if (result := get_result(hand, history, player)):
            return result

        view = (hand[player], *history)
        strategy = get_player_strategy(cumm_strategy.get(view, [0, 0]))
        return -sum(
            probability * dfs(hand, (*history, action), player^1, policy)
            for action, probability in zip((PASS, CALL), strategy)
        )

    return sum(dfs(hand, (), 0, cumm_strategy) for hand in deals) / len(deals)

def plot_convergence_rate(iterations):
    x = numpy.arange(0, iterations)
    y = numpy.zeros(iterations)

    def on_step(i, cumm_strategy):
        if True:
            y[i] = nash_conv(cumm_strategy)

    fig, ax = plt.subplots()
    train(iterations, on_step)
    ax.plot(x, y, label='NashConv')
    ax.legend(); ax.set_xlabel('iterations'); ax.set_ylabel('exploitability')
    ax.set_xscale('log'); ax.set_yscale('log')
    # plt.show()
    # plt.savefig('trials/kuhn_poker_convergence.png')


strat = train(10**4)
print(game_value(strat))
# print(nash_conv(strat))
# plot_convergence_rate(10**6)

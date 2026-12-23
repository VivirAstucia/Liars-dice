import random
import numpy
import matplotlib.pyplot as plt

ROCK = 0
PAPER = 1
SCISSORS = 2

payoff_matrix = numpy.array([
        [0, -1, 1],
        [1, 0, -1],
        [-1, 1, 0]
        ])

payoff_p1 = lambda p2_move: payoff_matrix[:, p2_move]
payoff_p2 = lambda p1_move: -payoff_matrix[p1_move]
get_payoff = lambda p1_move, p2_move: payoff_matrix[p1_move][p2_move]

def get_action(strategy) -> int:
    # try:
    return numpy.random.choice([ROCK, PAPER, SCISSORS], p=strategy)
    # except:
    #     print(strategy)
    #     raise

def get_regret(payoff, expected_payoff):
    assert isinstance(expected_payoff, numpy.ndarray)
    return expected_payoff - payoff

def get_strategy(cumm_regret):
    pos_regret = numpy.maximum(cumm_regret, 0)
    if (tot_pos_regret := pos_regret.sum()) > 0:
        return pos_regret / tot_pos_regret
    return numpy.array([1/3, 1/3, 1/3])

def train(iterations:int, on_step = None):
    cumm_regret1 = numpy.zeros(3)
    cumm_regret2 = numpy.zeros(3)

    cumm_strategy1 = numpy.zeros(3)

    for T in range(1, iterations):
        strategy1 = get_strategy(cumm_regret1)
        strategy2 = get_strategy(cumm_regret2)

        action1 = get_action(strategy1)
        action2 = get_action(strategy2)

        payoff = get_payoff(action1, action2)

        regret1 = get_regret(payoff, payoff_p1(action2))
        regret2 = get_regret(payoff, payoff_p2(action1))

        cumm_regret1 += regret1
        cumm_regret2 += regret2

        cumm_strategy1 += strategy1

        if on_step: on_step(T, cumm_strategy1/T)

    return cumm_strategy1 / iterations

def plot_convergence_rate(iterations:int):
    x = numpy.arange(1, iterations)
    strategies = numpy.zeros((iterations-1, 3))

    def on_step(i, strategy1):
        strategies[i-1] = strategy1

    train(iterations, on_step)

    fig, ax = plt.subplots()
    ax.plot(x, strategies[:, 0], label='Rock')
    ax.plot(x, strategies[:, 1], label='Paper')
    ax.plot(x, strategies[:, 2], label='Scissors')
    ax.legend(); ax.set_xlabel('iterations'); ax.set_ylabel('probability')
    ax.hlines(1/3, xmin=0, xmax=iterations-1, color='black', linestyle='dashed', label='Nash equilibrium')
    ax.set_xscale('log')
    plt.show()

plot_convergence_rate(10**6)

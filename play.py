import torch
import numpy as np
import random
from copy import deepcopy
from tqdm import trange

import alphazero_tutorial as alpha

def random_opening(chess, num_moves=6):
    state = chess.get_initial_state()

    for _ in range(num_moves):
        valid_moves = chess.get_valid_moves(state)
        legal_actions = np.flatnonzero(valid_moves)

        action = np.random.choice(legal_actions)

        state = chess.get_next_state(
            state, action, state.player
        )

        if state.result != 2:
            return chess.get_initial_state()

    return state

def random_move(chess, state):
    valid = np.flatnonzero(chess.get_valid_moves(state))
    action = np.random.choice(valid)

    state = chess.get_next_state(state, action, state.player)

    return state
    

def model_move(chess, state, mcts):
    action_probs = mcts.search(state)
    action = np.argmax(action_probs)
    state = chess.get_next_state(state, action, state.player)

    return state

def play_model_v_model(model1_path, args1, n, model2_path=False, args2=False, spectate=False, rand=True):
    chess = alpha.Chess()

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    model1 = alpha.ResNet(chess, 4, 64, device)
    model1.eval()
    if not rand:
        model2 = alpha.ResNet(chess, 4, 64, device)
        model2.eval()

    model1.load_state_dict(torch.load(model1_path, map_location=device))
    mcts1 = alpha.MCTS(chess, args1, model1)
    if not rand:
        model2.load_state_dict(torch.load(model2_path, map_location=device))
        mcts2 = alpha.MCTS(chess, args2, model2)         

    model1_win = 0
    player2_win = 0
    draw = 0
    model1_turn = random.choice([1, -1])

    for i in trange(n, desc="Evaluating models"):
        if spectate:
            if model1_turn == 1:
                print('Model1 as white')
            else:
                print('Player2 as white')

        if i % 2 == 0:
            opening_state = random_opening(chess, 6)

        state = deepcopy(opening_state)

        while True:
            if spectate:
                state.position_print0()
        
            if state.player == model1_turn:
                state = model_move(chess, state, mcts1)
            else:
                if rand:
                    state = random_move(chess, state)
                else:
                    state = model_move(chess, state, mcts2)           

            if state.result != 2:
                result = state.result * model1_turn

                if result == 1:
                    model1_win += 1
                    print('model1 won')
                elif result == -1:
                    player2_win += 1
                    print('player2 won')
                else:
                    draw += 1
                    print(f'Draw: {state.draw_reason}')

                break

        model1_turn *= -1

    return model1_win, player2_win, draw

args1 = {
    'C': 2,
    'num_searches': 100,
    'epsilon': 0,
    'alpha': 0.3
}

args2 = args1.copy()

wins, losses, draws = play_model_v_model(
    'model1.pt',
    args1,
    10,
    'model2.pt',
    args2,
    False,
    False
)

score = (wins + 0.5 * draws) / (wins + losses + draws)

print(f"Model 1 score: {score * 100:.2f}%")
print(wins, losses, draws)
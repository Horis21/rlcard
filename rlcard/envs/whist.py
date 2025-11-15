import numpy as np
from collections import OrderedDict

from rlcard.envs import Env
from rlcard.games.whist import Game
from rlcard.games.whist.utils.action_event import ActionEvent

DEFAULT_GAME_CONFIG = {
        'game_size_round': 1
        }

class WhistEnv(Env):
    ''' Whist Environment
    '''

    def __init__(self, config):
        ''' Initialize the Whist environment
        '''
        self.name = 'whist'
        self.default_game_config = DEFAULT_GAME_CONFIG
        self.game = Game()
        super().__init__(config)
        self.whistPayoffDelegate = DefaultWhistPayoffDelegate()
        self.whistStateExtractor = DefaultWhistStateExtractor()
        state_shape_size = self.whistStateExtractor.get_state_shape_size()
        self.state_shape = [[1, state_shape_size] for _ in range(self.num_players)]
        self.action_shape = [None for _ in range(self.num_players)]

    def get_payoffs(self):
        ''' Get the payoffs of players.

        Returns:
            (list): A list of payoffs for each player.
        '''
        return self.whistPayoffDelegate.get_payoffs(game=self.game)

    def get_perfect_information(self):
        ''' Get the perfect information of the current state

        Returns:
            (dict): A dictionary of all the perfect information of the current state
        '''
        return self.game.round.get_perfect_information()

    def _extract_state(self, state):  # wch: don't use state 211126
        ''' Extract useful information from state for RL.

        Args:
            state (dict): The raw state

        Returns:
            (numpy.array): The extracted state
        '''
        return self.whistStateExtractor.extract_state(game=self.game)

    def _decode_action(self, action_id):
        ''' Decode Action id to the action in the game.

        Args:
            action_id (int): The id of the action

        Returns:
            (ActionEvent): The action that will be passed to the game engine.
        '''
        return ActionEvent.from_action_id(action_id=action_id)

    def _get_legal_actions(self):
        ''' Get all legal actions for current state.

        Returns:
            (list): A list of legal actions' id.
        '''
        raise NotImplementedError  # wch: not needed


class WhistPayoffDelegate:
    '''Base class for Whist payoff computation.'''
    def get_payoffs(self, game: Game):
        raise NotImplementedError

class DefaultWhistPayoffDelegate(WhistPayoffDelegate):
    '''
    Simple scoring system:
    - Player earns +10 per correct trick bid
    - +1 for each trick actually won
    - -5 penalty if they miss their bid
    '''
    def __init__(self):
        self.correct_bonus = 5
        self.trick_reward = 1

    def get_payoffs(self, game: Game):
        round_ = game.round
        payoffs = np.zeros(game.num_players, dtype=float)
        for pid in range(game.num_players):
            bid = round_.bids[pid]
            tricks_won = round_.tricks_taken[pid]
            if bid == tricks_won:
                payoffs[pid] = self.correct_bonus + bid * self.trick_reward
            else:
                payoffs[pid] = -abs(tricks_won - bid)
        return payoffs


class WhistStateExtractor:
    '''Interface class for Whist state extraction.'''

    def get_state_shape_size(self) -> int:
        raise NotImplementedError

    def extract_state(self, game: Game):
        raise NotImplementedError

    @staticmethod
    def get_legal_actions(game: Game):
        '''Return OrderedDict of legal action ids.'''
        # legal_actions = game.round.game.judger.get_legal_actions() if hasattr(game.round, "game") else game.round.judger.get_legal_actions()
        # legal_action_ids = {a.action_id: None for a in legal_actions}
        # return OrderedDict(legal_action_ids)

        legal_actions = game.judger.get_legal_actions()
        legal_actions_ids = {action_event.action_id: None for action_event in legal_actions}
        return OrderedDict(legal_actions_ids)

class DefaultWhistStateExtractor(WhistStateExtractor):
    def __init__(self):
        super().__init__()

    def get_state_shape_size(self) -> int:
        # TODO: Dynamic number of players
        state_shape_size = 0
        state_shape_size += 6 * 48 # hands_rep_size
        state_shape_size += 6 * 48 # trick_rep_size
        # TODO: Check hidden card if needed
        #state_shape_size += 48 # hidden_cards_rep_size
        state_shape_size += 6  # current_player_rep_size
        state_shape_size += 1  # is_bidding_rep_size
        state_shape_size += 9 * 6 # bid_amount_rep_size
        state_shape_size += 48  # trump_card_rep_size
        return state_shape_size

    def extract_state(self, game: Game):
        ''' Extract useful information from state for RL.

        Args:
            game (WhistGame): The game

        Returns:
            (numpy.array): The extracted state
        '''
        extracted_state = {}
        legal_actions: OrderedDict = self.get_legal_actions(game=game)
        raw_legal_actions = list(legal_actions.keys())
        current_player = game.round.get_current_player()
        current_player_id = current_player.player_id

        # construct hands_rep of hands of players
        # TODO: Check if correct for rounds of 1
        hands_rep = [np.zeros(48, dtype=int) for _ in range(game.num_players)]
        if not game.is_over():
            for player_id, player in enumerate(game.round.players):
                if (player.player_id == current_player_id) ^ game.size_round == 1:
                    for card in player.hand:
                        hands_rep[player_id][card.card_id] = 1

        # construct trick_pile_rep
        trick_pile_rep = [np.zeros(48, dtype=int) for _ in range(game.num_players)]
        if game.round.is_bidding_over() and not game.is_over():
            trick_moves = game.round.get_trick_moves()
            for move in trick_moves:
                player = move.player
                card = move.card
                trick_pile_rep[player.player_id][card.card_id] = 1

        # # construct hidden_card_rep
        # hidden_cards_rep = np.zeros(48, dtype=int)
        # for player in game.round.players:
        #     if (player.player_id != current_player_id) ^ game.size_round == 1:
        #         for card in player.hand:
        #             hidden_cards_rep[card.card_id] = 1

        # construct current_player_rep
        current_player_rep = np.zeros(game.num_players, dtype=int)
        current_player_rep[current_player_id] = 1

        # construct is_bidding_rep
        is_bidding_rep = np.array([0] if game.round.is_bidding_over() else [1])

        # construct bids_rep
        bids_rep = [np.zeros(9, dtype=int) for _ in range(game.num_players)]
        for pid, bid in enumerate(game.round.bids):
            bids_rep[pid][bid] = 1

        # construct trump_card_rep
        trump_card_rep = np.zeros(48, dtype=int)
        trump_card_rep[game.round.trump_card.card_id] = 1

        rep = []
        rep += hands_rep
        rep += trick_pile_rep
        #rep.append(hidden_cards_rep)
        rep.append(current_player_rep)
        rep.append(is_bidding_rep)
        rep += (bids_rep)
        rep.append(trump_card_rep)


        obs = np.concatenate(rep)
        extracted_state['obs'] = obs
        extracted_state['legal_actions'] = legal_actions
        extracted_state['raw_legal_actions'] = raw_legal_actions
        extracted_state['raw_obs'] = obs
        return extracted_state




from copy import deepcopy
from typing import List

import numpy as np

from rlcard.games.whist import Dealer
from rlcard.games.whist import Player
from rlcard.games.whist import Judger
from rlcard.games.whist.round import WhistRound
from rlcard.games.whist.utils.action_event import ActionEvent, PlayCardAction, BidAction


class WhistGame:

    def __init__(self, allow_step_back=False):
        ''' Initialize the class Whist Game
        '''
        self.allow_step_back: bool = allow_step_back
        self.np_random = np.random.RandomState()
        self.num_players: int = 6 #TODO: Add more player options
        self.round: WhistRound | None = None
        self.current_player_id: int = 0
        self.judger = Judger(game=self)
        self.actions: List[ActionEvent] = []
        self.history = []

    def configure(self, game_config):
        ''' Specifiy some game specific parameters, such as size of the round
        '''
        self.size_round = game_config['game_size_round']
        if self.size_round < 1 or self.size_round > 8:
            raise Exception(f'Invalid round size for a game of Whist: {self.size_round}')

    def init_game(self):
        ''' Initialilze the game

        Returns:
            state (dict): the first state of the game
            player_id (int): current player's id
        '''

        self.actions: List[ActionEvent] = []
        self.round = WhistRound(num_players=self.num_players, size_round = self.size_round, np_random=self.np_random)
        for player_id in range(self.num_players):
            player = self.round.players[player_id]
            self.round.dealer.deal_cards(player=player, num=self.num_players)
        self.current_player_id = self.round.current_player_id
        state = self.get_state(player_id=self.current_player_id)
        return state, self.current_player_id

    def step(self, action):
        ''' Perform game action and return next player number, and the state for next player
        '''
        if self.allow_step_back:
            # Maybe copy player, but likely not
            actions = deepcopy(self.actions)
            round_copy = deepcopy(self.round)
            self.history.append((actions, round_copy))

        if isinstance(action, PlayCardAction):
            self.round.play_card(action)
        elif isinstance(action, BidAction):
            self.round.make_bid(action)
        else:
            raise Exception(f"Invalid action={action}")

        self.actions.append(action)
        next_player_id = self.round.current_player_id
        next_state = self.round.get_state(next_player_id)
        return next_state, next_player_id

    def step_back(self):
        ''' Return to the previous state of the game

        Returns:
            Status (bool): check if the step back is success or not
        '''
        # while len(self.history) > 0:
        if len(self.history) > 0:
            self.actions, self.round = self.history.pop()
            return True
        return False
    def get_num_players(self):
        ''' Return the number of players in whist

        Returns:
            number_of_player (int): whist only have 1 player
        '''
        return self.num_players

    @staticmethod
    def get_num_actions():
        ''' Return the number of applicable actions

        Returns:
            number_of_actions (int)
        '''
        return ActionEvent.get_num_actions()

    def get_player_id(self):
        ''' Return the current player's id

        Returns:
            player_id (int): current player's id
        '''
        return self.round.current_player_id



    def get_state(self, player_id):
        ''' Return player's state

        Args:
            player_id (int): player id

        Returns:
            state (dict): corresponding player's state
        '''

        return self.round.get_state(player_id)

    def is_over(self):
        ''' Check if the game is over

        Returns:
            status (bool): True/False
        '''

        return self.round.is_over()

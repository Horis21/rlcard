from typing import List
from .utils.whist_card import WhistCard


class WhistPlayer:

    def __init__(self, player_id, np_random):
        ''' Initialize a Whist player class

        Args:
            player_id (int): id for the player
        '''
        if player_id < 0 or player_id > 5:
            raise Exception(f'WhistPlayer has invalid player_id: {player_id}')
        self.np_random = np_random
        self.player_id = player_id
        self.hand: List[WhistCard] = []
        # Maybe add bid

    def remove_card_from_hand(self, card: WhistCard):
        self.hand.remove(card)

    def get_player_id(self):
        ''' Return player's id
        '''
        return self.player_id

from .player import WhistPlayer
from .utils.whist_card import WhistCard
from typing import List

import numpy as np

class WhistDealer:
    ''' Initialize a Whist dealer class
    '''
    def __init__(self, np_random):

        ''' set shuffled_deck, set stock_pile
        '''
        self.np_random = np_random
        self.shuffled_deck: List[WhistCard] = WhistCard.get_deck()  # keep a copy of the shuffled cards at start of new hand
        self.np_random.shuffle(self.shuffled_deck)
        self.stock_pile: List[WhistCard] = self.shuffled_deck.copy()

    def deal_cards(self, player : WhistPlayer, num: int):
        ''' Deal some cards from stock_pile to one player

        Args:
            player (WhistPlayer): The WhistPlayer object
            num (int): The number of cards to be dealt
        '''
        for _ in range(num):
            player.hand.append(self.stock_pile.pop())

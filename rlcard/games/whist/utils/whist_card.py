from rlcard.games.base import Card


class WhistCard(Card):

    suits = ['C', 'D', 'H', 'S']
    ranks = ['3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A']

    @staticmethod
    def card(card_id: int):
        return _deck[card_id]

    @staticmethod
    def get_deck() -> [Card]:
        return _deck.copy()

    def __init__(self, suit: str, rank: str):
        super().__init__(suit=suit, rank=rank)
        suit_index = WhistCard.suits.index(self.suit)
        rank_index = WhistCard.ranks.index(self.rank)
        self.card_id = 12 * suit_index + rank_index

    def __str__(self):
        return f'{self.rank}{self.suit}'

    def __repr__(self):
        return f'{self.rank}{self.suit}'


# deck is always in order from 3C, ... KC, AC, 3D, ... KD, AD, 3H, ... KH, AH, 3S, ... KS, AS
_deck = [WhistCard(suit=suit, rank=rank) for suit in WhistCard.suits for rank in WhistCard.ranks]  # want this to be read-only

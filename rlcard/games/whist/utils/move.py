from .action_event import PlayCardAction, BidAction
from .whist_card import WhistCard
from ..player import WhistPlayer


class WhistMove:
    pass


class DealHandMove(WhistMove):
    def __init__(self, shuffled_deck: [WhistCard]):
        super().__init__()
        self.shuffled_deck = shuffled_deck

    def __str__(self):
        deck_text = " ".join([str(c) for c in self.shuffled_deck])
        return f"Shuffled [{deck_text}]"

class MakeBidMove(WhistMove):

    def __init__(self, player: WhistPlayer, bid_action: BidAction):
        super().__init__()
        self.player = player
        self.action = bid_action  # Note: keep type as BidAction rather than ActionEvent

    def __str__(self):
        return f'{self.player} bids {self.action}'


class PlayCardMove(WhistMove):
    def __init__(self, player: WhistPlayer, action: PlayCardAction):
        super().__init__()
        self.player = player
        self.action = action

    @property
    def card(self):
        return self.action.card

    def __str__(self):
        return f"{self.player} plays {self.action}"

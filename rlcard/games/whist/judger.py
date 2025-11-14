from typing import List

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from .game import WhistGame

from .utils.action_event import PlayCardAction
from .utils.action_event import ActionEvent, BidAction
from .utils.move import MakeBidMove, PlayCardMove
from .utils.whist_card import  WhistCard


class WhistJudger:

    '''
        Judger decides legal actions for current player
    '''

    def __init__(self, game: 'WhistGame'):
        ''' Initialize the class BridgeJudger
        :param game: WhistGame
        '''
        self.game: WhistGame = game

    def get_legal_actions(self) -> List[ActionEvent]:
        """
        :return: List[ActionEvent] of legal actions
        """
        legal_actions: List[ActionEvent] = []
        if not self.game.is_over():
            current_player = self.game.round.get_current_player()
            if not self.game.round.is_bidding_over():
                legal_bids = list(range(1, self.game.size_round+1))

                if (current_player.player_id + 1) % self.game.num_players == self.game.round.starting_player:
                    illegal_bid = self.game.size_round -  sum(b for b in self.game.round.bids if b is not None)
                    if illegal_bid in legal_bids:
                        legal_bids.remove(illegal_bid)

                for b in legal_bids:
                    legal_actions.append(BidAction(b))

            else:
                trick_moves = self.game.round.get_trick_moves()
                hand = current_player.hand
                legal_cards = hand
                if trick_moves and len(trick_moves) < self.game.num_players:
                    led_card: WhistCard = trick_moves[0].card
                    cards_of_led_suit = [card for card in hand if card.suit == led_card.suit]
                    if cards_of_led_suit:
                        legal_cards = cards_of_led_suit
                    elif self.game.round.trump_suit:
                        trump_cards = [card for card in hand if card.suit == self.game.round.trump_suit]
                        legal_cards = trump_cards if trump_cards else hand
                for card in legal_cards:
                    action = PlayCardAction(card=card)
                    legal_actions.append(action)
        return legal_actions

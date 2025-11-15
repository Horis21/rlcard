'''
    File name: test_whist_judger.py
'''

import unittest
import numpy as np

from rlcard.games.whist.game import WhistGame as Game
from rlcard.games.whist.judger import WhistJudger
from rlcard.games.whist.round import WhistRound
from rlcard.games.whist.player import WhistPlayer
from rlcard.games.whist.utils.action_event import BidAction, PlayCardAction
from rlcard.games.whist.utils.move import PlayCardMove
from rlcard.games.whist.utils.whist_card import WhistCard


class TestWhistJudger(unittest.TestCase):

    def _configured_game(self, size_round: int = 1) -> Game:
        game = Game()
        game.configure({'game_size_round': size_round})
        game.init_game()
        return game

    def test_bidding_legal_bids_non_last_bidder(self):
        game = self._configured_game(size_round=3)
        judger = WhistJudger(game)

        # Force bidding phase and choose a non-last bidder
        round_ = game.round
        round_.bids = [None] * game.num_players
        round_.current_player_id = round_.starting_player  # not the last bidder

        legal_actions = judger.get_legal_actions()
        bids = sorted(a.bid for a in legal_actions)
        self.assertEqual(bids, [0, 1, 2, 3])

    def test_bidding_illegal_last_bid_removed(self):
        game = self._configured_game(size_round=3)
        judger = WhistJudger(game)
        round_ = game.round

        # Last bidder is player just before starting_player
        round_.starting_player = 0
        round_.current_player_id = (round_.starting_player - 1) % game.num_players  # 5

        # Set bids of other players so that bid=1 would make total equal to total_tricks=3
        round_.bids = [1, 1, 0, 0, 0, None]  # sum of non-None = 2 -> illegal_bid = 1

        legal_actions = judger.get_legal_actions()
        bids = sorted(a.bid for a in legal_actions)
        self.assertNotIn(1, bids)
        self.assertTrue(all(0 <= b <= 3 for b in bids))

    def test_play_legal_actions_follow_led_suit(self):
        game = self._configured_game(size_round=2)
        judger = WhistJudger(game)
        round_ = game.round

        # Put round directly into playing phase (bids all non-None)
        round_.bids = [0] * game.num_players

        # Current player will be player 0
        round_.current_player_id = 0
        current_player: WhistPlayer = round_.players[0]

        # Clear all hands and give current player some custom cards
        for p in round_.players:
            p.hand = []

        deck = WhistCard.get_deck()
        # Two hearts and one club
        heart1 = next(c for c in deck if c.suit == 'H')
        heart2 = next(c for c in deck if c.suit == 'H' and c is not heart1)
        club = next(c for c in deck if c.suit == 'C')
        current_player.hand = [heart1, heart2, club]

        # Trick has started with a heart
        led_card = next(c for c in deck if c.suit == 'H' and c not in current_player.hand)
        leader = round_.players[1]
        round_.trick_moves = [PlayCardMove(leader, PlayCardAction(led_card))]
        round_.lead_suit = led_card.suit
        round_.trump_suit = None  # no trump constraints

        legal_actions = judger.get_legal_actions()
        self.assertTrue(legal_actions)
        # Must follow hearts; club should not be legal
        for a in legal_actions:
            self.assertIsInstance(a, PlayCardAction)
            self.assertEqual(a.card.suit, 'H')
        self.assertEqual({a.card for a in legal_actions}, {heart1, heart2})

    def test_play_must_use_trump_when_no_led_suit(self):
        game = self._configured_game(size_round=2)
        judger = WhistJudger(game)
        round_ = game.round

        round_.bids = [0] * game.num_players
        round_.current_player_id = 0
        current_player: WhistPlayer = round_.players[0]

        for p in round_.players:
            p.hand = []

        deck = WhistCard.get_deck()
        trump = next(c for c in deck if c.suit == 'S')
        non_trump = next(c for c in deck if c.suit == 'D')
        current_player.hand = [trump, non_trump]

        # Led suit is hearts, current player has no hearts but has trump
        heart_lead = next(c for c in deck if c.suit == 'H')
        leader = round_.players[1]
        round_.trick_moves = [PlayCardMove(leader, PlayCardAction(heart_lead))]
        round_.lead_suit = 'H'
        round_.trump_suit = 'S'

        legal_actions = judger.get_legal_actions()
        self.assertTrue(legal_actions)
        # Only trump card should be legal
        self.assertEqual(len(legal_actions), 1)
        self.assertEqual(legal_actions[0].card, trump)

    def test_play_any_card_when_no_led_suit_and_no_trump(self):
        game = self._configured_game(size_round=2)
        judger = WhistJudger(game)
        round_ = game.round

        round_.bids = [0] * game.num_players
        round_.current_player_id = 0
        current_player: WhistPlayer = round_.players[0]

        for p in round_.players:
            p.hand = []

        deck = WhistCard.get_deck()
        cards = [deck[0], deck[10], deck[20]]
        current_player.hand = cards[:]

        # Led suit is hearts, current player has no hearts and trump_suit is None
        heart_lead = next(c for c in deck if c.suit == 'H')
        leader = round_.players[1]
        round_.trick_moves = [PlayCardMove(leader, PlayCardAction(heart_lead))]
        round_.lead_suit = 'H'
        round_.trump_suit = None

        legal_actions = judger.get_legal_actions()
        self.assertTrue(legal_actions)
        self.assertEqual({a.card for a in legal_actions}, set(cards))

    def test_no_legal_actions_when_game_over(self):
        # Use a fresh round directly
        np_random = np.random.RandomState(0)
        round_ = WhistRound(num_players=6, size_round=1, np_random=np_random)

        class DummyGame:
            def __init__(self, round_):
                self.round = round_
                self.num_players = round_.num_players
                self.size_round = round_.total_tricks

            def is_over(self):
                return self.round.is_over()

        game = DummyGame(round_)
        judger = WhistJudger(game)

        # Force game to be over
        round_.total_cards_played = round_.total_tricks * round_.num_players
        legal_actions = judger.get_legal_actions()
        self.assertEqual(legal_actions, [])


if __name__ == '__main__':
    unittest.main()

'''
    File name: test_whist_round.py
'''

import unittest
import numpy as np

from rlcard.games.whist.round import WhistRound
from rlcard.games.whist.utils.action_event import BidAction, PlayCardAction
from rlcard.games.whist.utils.move import PlayCardMove
from rlcard.games.whist.utils.whist_card import WhistCard


class TestWhistRound(unittest.TestCase):

    def test_make_bid_valid_and_turn_rotation(self):
        np_random = np.random.RandomState(1)
        round_ = WhistRound(num_players=6, size_round=3, np_random=np_random)

        # Start from a known player
        round_.starting_player = 5
        round_.current_player_id = 5
        round_.bids = [None] * 6

        action = BidAction(2)
        round_.make_bid(action)

        self.assertEqual(round_.bids[5], 2)
        self.assertEqual(round_.current_player_id, 0)
        self.assertEqual(len(round_.move_sheet), 2)  # deal move + bid move

    def test_make_bid_invalid_too_high(self):
        np_random = np.random.RandomState(2)
        round_ = WhistRound(num_players=6, size_round=2, np_random=np_random)

        round_.current_player_id = 0
        with self.assertRaises(Exception):
            round_.make_bid(BidAction(3))  # > total_tricks

    def test_make_bid_invalid_last_equal_total(self):
        np_random = np.random.RandomState(3)
        round_ = WhistRound(num_players=6, size_round=3, np_random=np_random)

        round_.starting_player = 0
        # Last bidder is (starting_player - 1) % num_players = 5
        round_.current_player_id = 5
        round_.bids = [1, 1, 0, 0, 0, None]  # sum of non-None = 2; bid=1 would make 3

        with self.assertRaises(Exception):
            round_.make_bid(BidAction(1))

    def test_is_bidding_over(self):
        np_random = np.random.RandomState(4)
        round_ = WhistRound(num_players=6, size_round=1, np_random=np_random)

        self.assertFalse(round_.is_bidding_over())
        round_.bids = [0, 0, 0, 0, 0, 0]
        self.assertTrue(round_.is_bidding_over())

    def test_play_card_follow_suit_enforced(self):
        np_random = np.random.RandomState(5)
        round_ = WhistRound(num_players=3, size_round=2, np_random=np_random)

        # Prepare hands
        for p in round_.players:
            p.hand = []

        deck = WhistCard.get_deck()
        club = next(c for c in deck if c.suit == 'C')
        heart = next(c for c in deck if c.suit == 'H')

        # Player 0 has both club and heart
        round_.players[0].hand = [club, heart]

        # Trick led with a club
        leader = round_.players[1]
        round_.trick_moves = [PlayCardMove(leader, PlayCardAction(club))]
        round_.lead_suit = 'C'
        round_.trump_suit = None
        round_.current_player_id = 0

        # Attempt to play heart should fail (must follow clubs)
        with self.assertRaises(Exception):
            round_.play_card(PlayCardAction(heart))

    def test_play_card_trump_enforced(self):
        np_random = np.random.RandomState(6)
        round_ = WhistRound(num_players=3, size_round=2, np_random=np_random)

        for p in round_.players:
            p.hand = []

        deck = WhistCard.get_deck()
        trump = next(c for c in deck if c.suit == 'S')
        other = next(c for c in deck if c.suit == 'D')

        round_.players[0].hand = [trump, other]

        # Led hearts, player 0 has no hearts but has trump
        heart_lead = next(c for c in deck if c.suit == 'H')
        leader = round_.players[1]
        round_.trick_moves = [PlayCardMove(leader, PlayCardAction(heart_lead))]
        round_.lead_suit = 'H'
        round_.trump_suit = 'S'
        round_.current_player_id = 0

        with self.assertRaises(Exception):
            round_.play_card(PlayCardAction(other))

    def test_resolve_trick_winner_and_rotation(self):
        np_random = np.random.RandomState(7)
        round_ = WhistRound(num_players=6, size_round=1, np_random=np_random)

        for p in round_.players:
            p.hand = []

        deck = WhistCard.get_deck()
        # Non-trump hearts of increasing rank
        h1 = next(c for c in deck if c.suit == 'H')
        h2 = next(c for c in deck if c.suit == 'H' and c.card_id > h1.card_id)
        trump = next(c for c in deck if c.suit == 'S')
        h3 = next(c for c in deck if c.suit == 'H' and c.card_id > h2.card_id)
        h4 = next(c for c in deck if c.suit == 'H' and c.card_id > h3.card_id)
        h5 = next(c for c in deck if c.suit == 'H' and c.card_id > h4.card_id)

        round_.trump_suit = 'S'
        round_.starting_player = 0
        round_.current_player_id = 0
        round_.total_tricks = 1

        round_.players[0].hand = [h1]
        round_.players[1].hand = [h2]
        round_.players[2].hand = [trump]
        round_.players[3].hand = [h3]
        round_.players[4].hand = [h4]
        round_.players[5].hand = [h5]

        # Player 0 plays h1
        round_.play_card(PlayCardAction(h1))
        # Player 1 plays h2
        round_.play_card(PlayCardAction(h2))
        # Player 2 plays trump; trick ends and winner is player 2
        round_.play_card(PlayCardAction(trump))
        round_.play_card(PlayCardAction(h3))
        round_.play_card(PlayCardAction(h4))
        round_.play_card(PlayCardAction(h5))

        self.assertEqual(round_.tricks_taken[2], 1)
        self.assertEqual(round_.current_player_id, 2)
        self.assertEqual(round_.total_cards_played, 6)
        self.assertTrue(round_.is_over())
        self.assertEqual(len(round_.trick_moves), 0)

    def test_get_state_round_of_one_shows_other_hands(self):
        np_random = np.random.RandomState(8)
        round_ = WhistRound(num_players=3, size_round=1, np_random=np_random)

        for p in round_.players:
            p.hand = []

        deck = WhistCard.get_deck()
        c0 = deck[0]
        c1 = deck[1]
        c2 = deck[2]
        round_.players[0].hand = [c0]
        round_.players[1].hand = [c1]
        round_.players[2].hand = [c2]

        # For total_tricks == 1, player sees others' cards instead of own
        state0 = round_.get_state(0)
        self.assertEqual(set(state0['hand']), {c1, c2})

        # For larger rounds, player sees only own hand
        round_.total_tricks = 2
        state0_large = round_.get_state(0)
        self.assertEqual(state0_large['hand'], [c0])

    def test_get_perfect_information(self):
        np_random = np.random.RandomState(9)
        round_ = WhistRound(num_players=6, size_round=2, np_random=np_random)

        # Deal some cards manually
        deck = WhistCard.get_deck()
        for i, p in enumerate(round_.players):
            p.hand = [deck[i]]

        # Mark bidding as over
        round_.bids = [0] * round_.num_players

        # Add one trick move for player 0
        move = PlayCardMove(round_.players[0], PlayCardAction(deck[0]))
        round_.trick_moves = [move]

        info = round_.get_perfect_information()
        self.assertIn('move_count', info)
        self.assertIn('current_player_id', info)
        self.assertIn('round_size', info)
        self.assertIn('hands', info)
        self.assertIn('trick_moves', info)

        self.assertEqual(len(info['hands']), round_.num_players)
        self.assertEqual(len(info['trick_moves']), round_.num_players)
        self.assertEqual(info['trick_moves'][0], deck[0])


if __name__ == '__main__':
    unittest.main()

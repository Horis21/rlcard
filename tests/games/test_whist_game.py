'''
    File name: test_whist_game.py
'''

import unittest
import numpy as np

from rlcard.games.whist.game import WhistGame as Game
from rlcard.games.whist.dealer import WhistDealer
from rlcard.games.whist.player import WhistPlayer
from rlcard.games.whist.utils.whist_card import WhistCard
from rlcard.games.whist.utils.action_event import BidAction, PlayCardAction


class TestWhistGame(unittest.TestCase):

    def _configured_game(self, allow_step_back: bool = False) -> Game:
        game = Game(allow_step_back=allow_step_back)
        game.configure({'game_size_round': 1})
        return game

    def test_get_num_players(self):
        game = self._configured_game()
        num_players = game.get_num_players()
        self.assertEqual(num_players, 6)

    def test_get_num_actions(self):
        game = self._configured_game()
        num_actions = game.get_num_actions()
        # 48 card play actions + 9 bid actions
        self.assertEqual(num_actions, 48 + 9)

    def test_whist_dealer(self):
        dealer = WhistDealer(np.random.RandomState())
        current_deck = WhistCard.get_deck()
        self.assertEqual(len(current_deck), 48)
        deck_card_ids = [card.card_id for card in current_deck]
        self.assertEqual(deck_card_ids, list(range(48)))

        # Deal some cards
        player = WhistPlayer(player_id=0, np_random=np.random.RandomState())
        dealer.deal_cards(player=player, num=6)
        self.assertEqual(len(dealer.shuffled_deck), 48)
        self.assertEqual(len(dealer.stock_pile), 42)
        self.assertEqual(len(player.hand), 6)

        # Pop top_card from current_deck (should not affect WhistCard.get_deck())
        top_card = current_deck.pop(-1)
        self.assertIsInstance(top_card, WhistCard)
        self.assertEqual(len(current_deck), 47)
        self.assertEqual(len(WhistCard.get_deck()), 48)

    def test_init_game(self):
        game = self._configured_game()
        state, current_player = game.init_game()
        player_ids = list(range(game.get_num_players()))

        # Initial move sheet only has the deal move created in WhistRound
        self.assertEqual(len(game.round.move_sheet), 1)
        self.assertIn(current_player, player_ids)
        self.assertEqual(len(game.actions), 0)

        # Each player has been dealt size_round cards
        for pid in player_ids:
            self.assertEqual(len(game.round.players[pid].hand), game.size_round)

        # Dealer deck sizes
        self.assertEqual(len(game.round.dealer.shuffled_deck), 48)
        # 6 players × 1 cards dealt = 6 cards removed from stock_pile for rounds of 1
        self.assertEqual(len(game.round.dealer.stock_pile), 48 - game.num_players * game.size_round - 1 if  game.size_round != 8 else 0)

        # Returned state matches the current_player
        self.assertEqual(state['player_id'], current_player)

    def test_first_legal_bids(self):
        game = self._configured_game()
        _, current_player_id = game.init_game()

        # At the beginning we are in bidding phase
        self.assertFalse(game.round.is_bidding_over())

        for _ in range(game.num_players):
            legal_actions = game.judger.get_legal_actions()
            # In bidding phase, only BidAction instances are legal
            self.assertTrue(all(isinstance(a, BidAction) for a in legal_actions))
            # For size_round=1, legal bids are subset of {0, 1}
            bids = sorted(a.bid for a in legal_actions)
            self.assertTrue(all(b in [0, 1] for b in bids))
            _, next_player_id = game.step(legal_actions[0])
            current_player_id = next_player_id

        self.assertTrue(game.round.is_bidding_over())

    def test_step_and_transitions(self):
        game = self._configured_game()
        _, current_player_id = game.init_game()

        # Make a single bid and verify transition
        legal_actions = game.judger.get_legal_actions()
        self.assertTrue(legal_actions)
        action = legal_actions[0]
        self.assertIsInstance(action, BidAction)

        next_state, next_player_id = game.step(action)
        self.assertIn(next_player_id, range(game.num_players))
        self.assertEqual(next_state['current_player_id'], next_player_id)
        self.assertEqual(len(game.actions), 1)

    def test_play_full_round(self):
        game = self._configured_game()
        _, next_player_id = game.init_game()

        # Bidding phase
        while not game.round.is_bidding_over():
            current_player_id = game.round.current_player_id
            self.assertEqual(current_player_id, next_player_id)
            legal_actions = game.judger.get_legal_actions()
            self.assertTrue(legal_actions)
            self.assertTrue(all(isinstance(a, BidAction) for a in legal_actions))
            # Always take the first legal bid
            _, next_player_id = game.step(legal_actions[0])

        # After bidding we must have all bids filled
        self.assertTrue(all(b is not None for b in game.round.bids))

        # Playing phase
        while not game.is_over():
            self.assertNotEqual(sum(game.round.bids), game.size_round) # Someone has to lose
            current_player_id = game.round.current_player_id
            self.assertEqual(current_player_id, next_player_id)
            legal_actions = game.judger.get_legal_actions()
            self.assertTrue(legal_actions)
            self.assertTrue(all(isinstance(a, PlayCardAction) for a in legal_actions))
            # Always take the first legal play
            _, next_player_id = game.step(legal_actions[0])

        # Game over condition matches cards played
        self.assertTrue(game.is_over())
        self.assertEqual(
            game.round.total_cards_played,
            game.round.total_tricks * game.num_players,
        )
        # Each player has played all of their cards
        for player in game.round.players:
            self.assertEqual(len(player.hand), 0)

    def test_step_back(self):
        game = self._configured_game(allow_step_back=True)
        state, _ = game.init_game()
        initial_hands = [list(p.hand) for p in game.round.players]

        # Perform a legal bid
        legal_actions = game.judger.get_legal_actions()
        self.assertTrue(legal_actions)
        game.step(legal_actions[0])

        # Step back should restore previous round state
        success = game.step_back()
        self.assertTrue(success)
        restored_hands = [list(p.hand) for p in game.round.players]
        self.assertEqual(initial_hands, restored_hands)
        self.assertEqual(len(game.actions), 0)

        # No more history to step back to
        success = game.step_back()
        self.assertFalse(success)


if __name__ == '__main__':
    unittest.main()

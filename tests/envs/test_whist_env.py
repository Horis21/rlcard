'''
    File name: test_whist_env.py
'''

import unittest
import numpy as np

import rlcard
from rlcard.games.whist.utils.action_event import PlayCardAction, BidAction


class TestWhistEnv(unittest.TestCase):

    def test_init_and_extract_state(self):
        env = rlcard.make('whist')
        state, player_id = env.reset()
        # obs length should match state_shape for a single player
        self.assertEqual(len(state['obs']), env.state_shape[player_id][1])

    def test_decode_action(self):
        env = rlcard.make('whist')

        # Card-play actions (0–47)
        action = env._decode_action(0)
        self.assertIsInstance(action, PlayCardAction)
        self.assertEqual(action.card.card_id, 0)

        action = env._decode_action(47)
        self.assertIsInstance(action, PlayCardAction)
        self.assertEqual(action.card.card_id, 47)

        # Bid actions (48–56)
        action = env._decode_action(48)
        self.assertIsInstance(action, BidAction)
        self.assertEqual(action.bid, 0)

        action = env._decode_action(56)
        self.assertIsInstance(action, BidAction)
        self.assertEqual(action.bid, 8)

    def test_get_payoffs_after_play(self):
        env = rlcard.make('whist')
        env.reset()

        # Bidding phase
        while not env.game.round.is_bidding_over():
            legal_action_ids = list(env.whistStateExtractor.get_legal_actions(env.game).keys())
            self.assertTrue(legal_action_ids)
            action_id = legal_action_ids[0]
            env.step(action_id)

        # Playing phase
        while not env.is_over():
            legal_action_ids = list(env.whistStateExtractor.get_legal_actions(env.game).keys())
            self.assertTrue(legal_action_ids)
            action_id = np.random.choice(legal_action_ids)
            env.step(action_id)

        payoffs = env.get_payoffs()
        self.assertEqual(len(payoffs), env.game.num_players)
        for p in payoffs:
            self.assertIsInstance(p, (int, float))

    def test_step_back(self):
        # With step-back allowed
        env = rlcard.make('whist', config={'allow_step_back': True})
        _, player_id = env.reset()

        # Take one legal action
        legal_action_ids = list(env.whistStateExtractor.get_legal_actions(env.game).keys())
        self.assertTrue(legal_action_ids)
        env.step(legal_action_ids[0])

        # Step back should succeed and return to same player
        _, back_player_id = env.step_back()
        self.assertEqual(player_id, back_player_id)

        # No more history to step back to
        self.assertFalse(env.step_back())

        # Without step-back allowed, calling step_back should raise
        env = rlcard.make('whist')
        with self.assertRaises(Exception):
            env.step_back()


if __name__ == '__main__':
    unittest.main()

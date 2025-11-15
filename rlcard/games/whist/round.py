import random
from typing import List
from .utils.action_event import PlayCardAction, BidAction
from .utils.move import DealHandMove, PlayCardMove, WhistMove, MakeBidMove
from .dealer import WhistDealer
from .player import WhistPlayer


class WhistRound:
    def __init__(self, num_players: int, size_round: int, np_random):
        self.num_players = num_players
        self.np_random = np_random

        self.dealer = WhistDealer(np_random)
        self.players: List[WhistPlayer] = [WhistPlayer(i, np_random) for i in range(num_players)]

        # Shuffle & deal
        self.move_sheet: List[WhistMove] = []
        self.move_sheet.append(DealHandMove(self.dealer.shuffled_deck))

        # for player in self.players:
        #     self.dealer.deal_cards(player, num=size_round)


        # Determine trump
        self.trump_suit = None
        if size_round != 8:
            self.trump_card = self.dealer.stock_pile.pop()
            self.trump_suit = self.trump_card.suit

        # Bidding phase
        self.bids = [None] * num_players
        self.total_tricks = size_round
        self.starting_player = np_random.randint(num_players)
        self.current_player_id = self.starting_player

        self.tricks_taken = [0] * num_players
        self.lead_suit = None
        self.total_cards_played = 0
        self.trick_moves: List[PlayCardMove] = []

    def make_bid(self, action: BidAction):
        """Player declares how many tricks they expect to take."""
        player = self.players[self.current_player_id]
        player_id = player.player_id
        bid = action.bid
        if bid > self.total_tricks:
            raise Exception(f"Invalid bid={bid}, cannot exceed {self.total_tricks}")
        if player_id == (self.starting_player - 1) % self.num_players:
            if sum(b for b in self.bids if b is not None) + bid == self.total_tricks:
                raise Exception("Last player's bid cannot make total equal to total tricks")
        self.bids[player_id] = bid
        move = MakeBidMove(player, action)
        self.move_sheet.append(move)
        self.current_player_id = (self.current_player_id + 1) % self.num_players


    def play_card(self, action: PlayCardAction):
        player = self.players[self.current_player_id]
        #print(f"Player {player.player_id} plays {action.card}")
        card = action.card

        # Enforce following suit / trump rule
        if self.lead_suit is None:
            self.lead_suit = card.suit
        else:
            player_suits = set(c.suit for c in player.hand)
            #player_suits = [c for c in player.hand if c.suit == self.lead_suit]
            if self.lead_suit in player_suits and card.suit != self.lead_suit:
                raise Exception(f"{player} must follow suit {self.lead_suit}")
            if self.trump_suit is not None and card.suit != self.lead_suit and self.trump_suit != card.suit and self.trump_suit in player_suits:
                raise Exception(f"{player} must play trump card")


        player.remove_card_from_hand(card)
        move = PlayCardMove(player, action)
        self.trick_moves.append(move)
        self.move_sheet.append(move)
        self.total_cards_played += 1

        if (self.current_player_id + 1) % self.num_players == self.starting_player:
            winner = self.resolve_trick_winner()
            self.tricks_taken[winner.player_id] += 1
            self.trick_moves.clear()
            self.lead_suit = None
            self.current_player_id = winner.player_id
        else:
            self.current_player_id = (self.current_player_id + 1) % self.num_players

    def get_trick_moves(self) -> List[PlayCardMove]:
        return self.trick_moves

    def resolve_trick_winner(self):
        """Determine winner of the current trick."""
        winning_move = self.trick_moves[0]
        for move in self.trick_moves[1:]:
            if move.card.suit == winning_move.card.suit and move.card.card_id > winning_move.card.card_id:
                winning_move = move
            elif self.trump_suit and move.card.suit == self.trump_suit:
                winning_move = move
        return winning_move.player

    def is_bidding_over(self) -> bool:
        """Return True if all bids have been placed."""
        return None not in self.bids

    def get_current_player(self) -> WhistPlayer:
        current_player_id = self.current_player_id
        return None if current_player_id is None else self.players[current_player_id]

    def is_over(self):
        """Return True if all cards are played."""
        return self.total_cards_played == self.total_tricks * self.num_players

    def get_state(self, player_id: int):
        """Return the information available to the given player."""
        player = self.players[player_id]
        if self.total_tricks == 1:
            visible_cards = [card for p in self.players for card in p.hand if p.player_id != player_id]
            hand_view = visible_cards
        else:
            hand_view = player.hand

        return {
            "player_id": player_id,
            "current_player_id": self.current_player_id,
            "hand": hand_view,
            "trump_card": self.trump_card,
            "trump_suit": self.trump_suit,
            "trick_moves": [str(m) for m in self.trick_moves],
            "bids": self.bids
        }

    def get_perfect_information(self):
        state = {}
        # TODO: Dynamic player nr
        trick_moves = [None, None, None, None, None, None]
        if self.is_bidding_over():
            for trick_move in self.get_trick_moves():
                trick_moves[trick_move.player.player_id] = trick_move.card
        state['move_count'] = len(self.move_sheet)
        state['current_player_id'] = self.current_player_id
        state['round_size'] = self.total_tricks
        state['hands'] = [player.hand for player in self.players]
        state['trick_moves'] = trick_moves
        return state

    def print_scene(self):
        print(f"===== Whist Round ({self.total_tricks} cards/player) =====")
        print(f"Bids so far: {self.bids}")
        print(f"Trump: {self.trump_suit if self.trump_suit else 'No Trump'}")
        for player in self.players:
            print(f"{player}: {[str(c) for c in player.hand]}")
        print(f"Current player: {self.current_player_id}")
        print(f"Trick so far: {[str(m.card) for m in self.trick_moves]}")

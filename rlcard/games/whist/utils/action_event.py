from .whist_card import WhistCard

# ====================================
# Action_ids:
#   0–47 → play card action ids
#   48-56 -> bid action ids
# ====================================


class ActionEvent:
    first_play_card_action_id = 0
    first_bid_action_id = 48

    def __init__(self, action_id: int):
        self.action_id = action_id

    @staticmethod
    def from_action_id(action_id: int):
        if 0 <= action_id < 48:
            card = WhistCard.card(card_id=action_id)
            return PlayCardAction(card)
        if 48 <= action_id < 57:
            bid = action_id - ActionEvent.first_bid_action_id
            return BidAction(bid)
        raise Exception(f"Invalid action_id={action_id}")

    @staticmethod
    def get_num_actions():
        return 48 + 9

class BidAction(ActionEvent):
    def __init__(self, bid: int):
        bid_action_id = ActionEvent.first_bid_action_id + bid
        super().__init__(action_id=bid_action_id)
        self.bid = bid

    def __str__(self):
        return str(self.bid)

    def __repr__(self):
        return str(self.bid)

class PlayCardAction(ActionEvent):
    def __init__(self, card: WhistCard):
        play_card_action_id = ActionEvent.first_play_card_action_id + card.card_id
        super().__init__(action_id=play_card_action_id)
        self.card: WhistCard = card

    def __str__(self):
        return str(self.card)

    def __repr__(self):
        return str(self.card)

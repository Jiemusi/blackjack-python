import random

class Card(object):

    def __init__(self, suit, value):
        self.suit = suit
        self.value = value

    def __str__(self):
        return f"{self.value} of {self.suit}"

class Deck(object):

    def __init__(self, num_decks=6):
        self.num_decks = num_decks
        self.cards = []
        self.build()
        self.shuffle()

    def build(self):
        values = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
        suits = ["Hearts", "Diamonds", "Clubs", "Spades"]
        self.cards = [
            Card(suit, value)
            for _ in range(self.num_decks)
            for suit in suits
            for value in values
        ]

    def shuffle(self):
        random.shuffle(self.cards)

    def deal(self):
        if len(self.cards) < (52 * self.num_decks) // 4:
            self.build()
            self.shuffle()
        return self.cards.pop()

    def cheat(self):
        print(f"The next card is {self.cards[len(self.cards)-1]}")



class Hand(object):

    def __init__(self):
        self.cards = []
        self.value = 0
        self.aces = 0

    def add_card(self, card):
        self.cards.append(card)

        if card.value in ("J", "Q", "K"):
            self.value += 10
        elif card.value == "A":
            self.value += 11
            self.aces += 1
        else:
            self.value += int(card.value)

        while self.value > 21 and self.aces:
            self.value -= 10  # Convert ace 11→1
            self.aces -= 1

    def __str__(self):
        return ", ".join(str(card) for card in self.cards)

def get_bid(player_money):
    while True:
        bid_value = input("What's your bid for this round? ")
        try:
            bid = float(bid_value)
        except ValueError:
            print("Please enter a valid number")
            continue
        if bid > player_money:
            print(f"Sorry, you only have {player_money}")
        elif bid <= 0:
            print("Sorry, bid must be greater than 0")
        else:
            return bid

def check_broke(player_money):
    if player_money == 0:
        return True

def check_blackjack(hand):
    return hand.value == 21

def check_bust(hand):
    return hand.value > 21

def compare(player_hand, dealer_hand, player_money, current_bid):
    if dealer_hand.value > player_hand.value:
        player_money -= current_bid
        print(f"You lost: ${current_bid}")
        print(f"Current money: {player_money}")
    elif dealer_hand.value < player_hand.value:
        player_money += current_bid
        print(f"You win: ${current_bid}")
        print(f"Current money: ${player_money}")
    else:
        print("-------PUSH--------")
        print("Current money:", player_money)
    return player_money

def card_to_ascii(card, hidden=False):
    """Convert card to ASCII representation"""
    if hidden:
        return [
            "┌───────┐",
            "│░░░░░░░│",
            "│░░░░░░░│",
            "│░░░░░░░│",
            "└───────┘"
        ]

    # Map suits to symbols
    suit_symbols = {"Hearts": "♥", "Diamonds": "♦",
                    "Clubs": "♣", "Spades": "♠"}

    value = card.value
    suit = suit_symbols[card.suit]

    if value == "10":
        return [
        "┌───────┐",
        f"│{value}     │",
        f"│   {suit}   │",
        f"│     {value}│",
        "└───────┘"
    ]

    return [
        "┌───────┐",
        f"│{value}      │",
        f"│   {suit}   │",
        f"│      {value}│",
        "└───────┘"
    ]


def display_hand(hand, is_dealer=False, hide_hole_card=False):
    """Print a hand of cards horizontally with proper hiding"""
    lines = [[] for _ in range(5)]

    for i, card in enumerate(hand.cards):
        # Hide ONLY the second card (index 1) for dealers
        hidden = is_dealer and hide_hole_card and i == 1
        card_art = card_to_ascii(card, hidden)

        for j, line in enumerate(card_art):
            lines[j].append(line)

    for line in lines:
        print("  ".join(line))

def show_both_hand(player_hand, dealer_hand, hide_hole):
    if hide_hole:
        if dealer_hand.cards[0].value in ["J", "Q", "K"]:
            value = "10"
        else:
            value = dealer_hand.cards[0].value
        print(f"\nDEALER'S HAND: ({value})")
    else:
        print(f"\nDEALER'S HAND: ({dealer_hand.value})")

    display_hand(dealer_hand, is_dealer=True, hide_hole_card=hide_hole)

    print(f"\nYOUR HAND: ({player_hand.value})")
    display_hand(player_hand)
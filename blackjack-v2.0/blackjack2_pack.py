from enum import Enum, auto
import random
from time import sleep
from enum import IntEnum

MAX_PLAYER_HANDS = 3
test_split = False

class HandStatus(IntEnum):
    ACTIVE = 0
    STAND = 1
    BUST = 2
    BLACKJACK = 3

class DealerStatus(IntEnum):
    UNKNOWN = 0  # before play
    STAND = 1  # 16-20
    BUST = 2
    BLACKJACK = 3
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

    def peek_next_card(self):
        print(f"The next card is {self.cards[len(self.cards)-1]}")

class Hand(object):

    def __init__(self, bet=0):
        self.cards = []
        self.value = 0
        self.aces = 0
        self.bet = bet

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

class GameState(Enum):
    Round_START = auto()
    BETTING = auto()
    DEALING = auto()
    PLAYER_TURN = auto()
    DEALER_TURN = auto()
    RESOLVE = auto()
    GAME_OVER = auto()

class BlackJack:
    def __init__(self):
        self.deck = Deck()
        self.hand_statuses = [HandStatus.ACTIVE]
        self.dealer_status = DealerStatus.UNKNOWN
        self.player_hands = [Hand()]
        self.dealer_hand = Hand()
        self.state = GameState.BETTING
        self.player_money = 1000

    def run(self):
        while self.state != GameState.GAME_OVER:
            if self.state == GameState.Round_START:
                self.start_round()
            if self.state == GameState.BETTING:
                self.handle_bet()
            elif self.state == GameState.DEALING:
                self.deal_cards()
            elif self.state == GameState.PLAYER_TURN:
                self.handle_player_turn()
            elif self.state == GameState.DEALER_TURN:
                self.handle_dealer_turn()
            elif self.state == GameState.RESOLVE:
                self.resolve_round()

    def show_hands(self, hide_hole):
        if hide_hole:
            if self.dealer_hand.cards[0].value in ["J", "Q", "K"]:
                value = "10"
            else:
                value = self.dealer_hand.cards[0].value
            print(f"\nDEALER'S HAND: ({value})")
        else:
            print(f"\nDEALER'S HAND: ({self.dealer_hand.value})")

        display_hand(self.dealer_hand, is_dealer=True, hide_hole_card=hide_hole)
        for hand in zip(self.player_hands, range(1, len(self.player_hands) + 1)):
            print(f"\nYOUR HAND {hand[1]}: ({hand[0].value})")
            display_hand(hand[0])

    def start_round(self):
        self.hand_statuses = [HandStatus.ACTIVE]
        self.dealer_status = DealerStatus.UNKNOWN
        self.player_hands = [Hand()]
        self.dealer_hand = Hand()

        self.state = GameState.BETTING

    def handle_bet(self):
        print(f"You currently have : {self.player_money} dollars.")
        bet = int(input("Your bet is: "))

        if bet <= self.player_money:
            self.player_hands[0].bet = bet
            self.player_money -= bet
            self.state = GameState.DEALING
        else:
            print("Insufficient fund. ")

    def deal_cards(self):
        if test_split:
            self.player_hands[0].add_card(Card("Hearts", "2"))  # Deal cards for both and show
            self.dealer_hand.add_card(self.deck.deal())
            self.player_hands[0].add_card(Card("Hearts", "2"))
            self.dealer_hand.add_card(self.deck.deal())
        else:
            self.player_hands[0].add_card(self.deck.deal())  # Deal cards for both and show
            self.dealer_hand.add_card(self.deck.deal())
            self.player_hands[0].add_card(self.deck.deal())
            self.dealer_hand.add_card(self.deck.deal())

        self.show_hands(True)
        if check_blackjack(self.player_hands[0]):
            self.hand_statuses[0] = HandStatus.BLACKJACK
            self.state = GameState.RESOLVE
        else:
            self.state = GameState.PLAYER_TURN

    def handle_player_turn(self):
        curr_hand_idx = 0
        while curr_hand_idx < len(self.player_hands):
            self.handle_player_hand(curr_hand_idx)
            curr_hand_idx += 1

        if any(status == HandStatus.STAND or status == HandStatus.BLACKJACK for status in self.hand_statuses):
            self.state = GameState.DEALER_TURN
        else:
            self.state = GameState.RESOLVE  # All hands busted

    def handle_player_hand(self, idx):
        curr_hand = self.player_hands[idx]
        while self.hand_statuses[idx] == HandStatus.ACTIVE:
            if len(curr_hand.cards) == 2 and curr_hand.cards[0].value == curr_hand.cards[1].value and len(self.player_hands) < MAX_PLAYER_HANDS:
                player_action = input("[H] hit, [S] stand, [D] Double Down, [T] Split:").upper()
            else:
                player_action = input("[H] hit, [S] stand, [D] double Down:").upper()

            match player_action:
                case "H":
                    curr_hand.add_card(self.deck.deal())
                    sleep(2)
                    # show_hands(self.player_hands[0], self.dealer_hand, hide_hole=True)
                    print("\n" * 10)
                    self.show_hands(True)
                case "S":
                    sleep(2)
                    self.hand_statuses[idx] = HandStatus.STAND
                case "D":
                    self.player_money -= curr_hand.bet
                    curr_hand.bet *= 2
                    curr_hand.add_card(self.deck.deal())
                    self.show_hands(True)
                    sleep(2)
                    self.hand_statuses[idx] = HandStatus.STAND
                case "T":
                    print("\n" * 10)
                    self.player_money -= curr_hand.bet
                    new_hand = Hand()
                    new_hand.bet = curr_hand.bet
                    second_card = curr_hand.cards.pop()
                    new_hand.add_card(second_card)
                    curr_hand.value -= int(second_card.value)
                    self.player_hands.append(new_hand)
                    self.hand_statuses.append(HandStatus.ACTIVE)
                    self.show_hands(True)
                    sleep(2)
                    print("\n" * 10)

                    # deal second cards
                    curr_hand.add_card(self.deck.deal())
                    self.show_hands(True)
                    sleep(2)

                    print("\n" * 10)
                    self.player_hands[-1].add_card(self.deck.deal())
                    self.show_hands(True)
                    sleep(2)

            if check_bust(curr_hand):
                self.hand_statuses[idx] = HandStatus.BUST
            elif check_blackjack(curr_hand):
                self.hand_statuses[idx] = HandStatus.BLACKJACK

    def handle_dealer_turn(self):
        self.show_hands(False)
        if self.dealer_hand.value >= 17:
            sleep(2)
            if self.dealer_hand.value <= 20:
                self.dealer_status = DealerStatus.STAND
            elif self.dealer_hand.value == 21:
                self.dealer_status = DealerStatus.BLACKJACK
            else:
                self.dealer_status = DealerStatus.BUST

            self.state = GameState.RESOLVE
        else:
            self.dealer_hand.add_card(self.deck.deal())
            sleep(2)

    def resolve_round(self):
        for hand in zip(self.player_hands, self.hand_statuses):
            match hand[1]:

                case HandStatus.STAND:
                    match self.dealer_status:
                        case DealerStatus.STAND:  # Compare
                            if hand[0].value == self.dealer_hand.value:  # Draw
                                self.player_money += hand[0].bet
                            elif hand[0].value > self.dealer_hand.value:  # Player wins
                                self.player_money += hand[0].bet * 2
                            else:  # Dealer wins
                                pass
                        case DealerStatus.BUST:  # Player wins
                            self.player_money += hand[0].bet * 2
                        case DealerStatus.BLACKJACK:  # Dealer wins
                            pass

                case HandStatus.BUST:
                    match self.dealer_status:
                        case DealerStatus.STAND:  # Dealer wins
                            pass
                        case DealerStatus.BUST:  # Draw
                            self.player_money += hand[0].bet
                        case DealerStatus.BLACKJACK:  # Dealer wins
                            pass

                case HandStatus.BLACKJACK:
                    match self.dealer_status:
                        case DealerStatus.UNKNOWN:  # Player starts with blackjack and wins
                            self.player_money += hand[0].bet * 2.5
                        case DealerStatus.STAND:  # Player wins
                            self.player_money += hand[0].bet * 2.5
                        case DealerStatus.BUST:  # Player wins
                            self.player_money += hand[0].bet * 2.5
                        case DealerStatus.BLACKJACK:  # Draw
                            self.player_money += hand[0].bet

        print(f"You currently have {self.player_money}")
        if self.player_money == 0:
            print("Out of fund, nice to play with you.")
            self.state = GameState.GAME_OVER
        else:
            player_choice = input("Would you like to play another round? Y/N")
            if player_choice == "Y":
                self.state = GameState.Round_START
            else:
                self.state = GameState.GAME_OVER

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

def check_blackjack(hand):
    return hand.value == 21

def check_bust(hand):
    return hand.value > 21


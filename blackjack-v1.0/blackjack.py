from time import sleep
from blackjack_pack import Deck, Hand, get_bid, check_broke, check_blackjack, check_bust, show_both_hand, compare

Deck = Deck()
print("Welcome to Blackjack")
player_money = int(input("How much money did you bring? "))
print("Cool.")
current_bid = get_bid(player_money)
print(f"You bid ${current_bid}")

while True:
    dealer_hand = Hand()
    player_hand = Hand()

    # Deal cards
    player_hand.add_card(Deck.deal())
    dealer_hand.add_card(Deck.deal())
    player_hand.add_card(Deck.deal())
    dealer_hand.add_card(Deck.deal())

    show_both_hand(player_hand, dealer_hand, hide_hole=True)

    if check_blackjack(dealer_hand):
        if check_blackjack(player_hand):
            sleep(2)
            print("\n" * 10)
            show_both_hand(player_hand, dealer_hand, hide_hole=False)
            print("Both have blackjack! Push!")
            print("Current money:", player_money)
            current_bid = get_bid(player_money)
            print(f"You bid ${current_bid}")
            continue
        else:
            sleep(2)
            print("\n" * 10)
            show_both_hand(player_hand, dealer_hand, hide_hole=False)
            print("Dealer has blackjack! You lose!")
            player_money -= current_bid
            print("Current money:", player_money)
            if check_broke(player_money):
                print("Wow, you are broke")
                break
            current_bid = get_bid(player_money)
            print(f"You bid ${current_bid}")
            continue

    first_card = True
    # Player's turn
    while not check_bust(player_hand) and not check_blackjack(player_hand):
        if player_money >= 2 * current_bid and first_card:
            # Deck.cheat()
            player_choice = input("Would you like another card? Y/N/D ")
        else:
            # Deck.cheat()
            player_choice = input("Would you like another card? Y/N ")
        if player_choice == "N" or player_choice == "n":
            break
        elif player_choice == "Y" or player_choice == "y":
            sleep(1)
            first_card = False
            player_hand.add_card(Deck.deal())
            if not check_blackjack(player_hand) or not check_bust(player_hand):
                print("\n" * 10)
                show_both_hand(player_hand, dealer_hand, hide_hole=True)
        elif player_choice == "D" or player_choice == "d":
            if player_money < 2 * current_bid:
                print("You dont have enough money for double down")
            elif not first_card:
                print("Double Down is not available")
            else:
                print("Double Down")
                current_bid *= 2
                sleep(1)
                player_hand.add_card(Deck.deal())
                show_both_hand(player_hand, dealer_hand, hide_hole=True)
                break

    if check_blackjack(player_hand):
        sleep(2)
        player_money += current_bid * 1.5
        print("Blackjack! You win:", current_bid * 1.5)
        print("Current money:", player_money)
        current_bid = get_bid(player_money)
        print(f"You bid ${current_bid}")
        continue

    if check_bust(player_hand):
        sleep(2)
        player_money -= current_bid
        print("You bust. You lost:", current_bid)
        print("Current money:", player_money)
        if check_broke(player_money):
            print("Wow, you are broke")
            break
        current_bid = get_bid(player_money)
        print(f"You bid ${current_bid}")
        continue

    # Dealer's turn
    sleep(2)
    show_both_hand(player_hand, dealer_hand, hide_hole=False)
    sleep(2)
    while dealer_hand.value < 17 and not check_bust(dealer_hand):
        print("\n" * 10)
        dealer_hand.add_card(Deck.deal())
        show_both_hand(player_hand, dealer_hand, hide_hole=False)
        sleep(2)

    if check_blackjack(dealer_hand):
        player_money -= current_bid
        print("Dealer has blackjack. You lost:", current_bid)
        print("Current money:", player_money)
        if check_broke(player_money):
            print("Wow, you are broke")
            break
        current_bid = get_bid(player_money)
        print(f"You bid ${current_bid}")
        continue

    if check_bust(dealer_hand):
        player_money += current_bid
        print("Dealer bust. You win:", current_bid)
        print("Current money:", player_money)
        current_bid = get_bid(player_money)
        print(f"You bid ${current_bid}")
        continue

    player_money = compare(player_hand, dealer_hand, player_money, current_bid)
    if check_broke(player_money):
        print("Wow, you are broke")
        break
    else:
        current_bid = get_bid(player_money)
        print(f"You bid ${current_bid}")
        continue
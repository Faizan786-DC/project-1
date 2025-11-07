"""
TPRG2131 – Programming for Technology II
Project 1 – Vending Machine
Student Name: Faizan Patel
Student ID: 100998579
Date: November 2025
"""

# ----------------------------------------------------------
# VENDING MACHINE PROGRAM (Final)
# ----------------------------------------------------------
# This program simulates a vending machine using a GUI
# and a simple state machine. The user can:
#   - Insert coins (5¢, 10¢, 25¢, $1, $2)
#   - Select one of 5 products
#   - Press RETURN to cancel and get coins back

import FreeSimpleGUI as sg
from time import sleep

# Raspberry Pi Hardware Setup (works with or without hardware)
hardware_present = False
try:
    from gpiozero import Button, Servo

    button = Button(5)          # RETURN button on pin 29
    servo = Servo(17)           # Servo control on pin 11
    hardware_present = True
    print("Running on Raspberry Pi with hardware.")
except Exception as e:
    print("Running in simulation mode (no hardware).")
    print("Reason:", e)

TESTING = True
def log(s):
    """Print log messages only when testing."""
    if TESTING:
        print(s)
# STATE MACHINE CLASSES
class State:
    """Base class for all states."""
    _NAME = ""

    @property
    def name(self):
        return self._NAME

    def on_entry(self, machine): pass
    def on_exit(self, machine): pass
    def update(self, machine): pass


class VendingMachine:
    """Main vending machine class with all states and logic."""

    # Product list (name: (display name, price in cents))
    PRODUCTS = {
        "item1": ("Chocolate Bar", 150),
        "item2": ("Chips", 125),
        "item3": ("Soda", 200),
        "item4": ("Candy", 100),
        "item5": ("Gum", 75)
    }

    # Coins (button name: (display name, value in cents))
    COINS = {
        "5": ("5 cents", 5),
        "10": ("10 cents", 10),
        "25": ("25 cents", 25),
        "1": ("1 dollar", 100),
        "2": ("2 dollars", 200)
    }

    def __init__(self):
        self.state = None
        self.states = {}
        self.event = ""
        self.amount = 0
        self.change_due = 0
        self.coin_values = sorted([v[1] for v in self.COINS.values()], reverse=True)

    def add_state(self, state):
        self.states[state.name] = state

    def go_to_state(self, state_name):
        if self.state:
            self.state.on_exit(self)
        self.state = self.states[state_name]
        self.state.on_entry(self)

    def update(self):
        if self.state:
            self.state.update(self)

    def add_coin(self, coin):
        """Add the coin value to total."""
        self.amount += self.COINS[coin][1]

    def button_action(self):
        """Physical RETURN button callback."""
        self.event = 'RETURN'
        self.update()

# Individual States
class WaitingState(State):
    """Machine is waiting for first coin."""
    _NAME = "waiting"

    def update(self, machine):
        if machine.event in machine.COINS:
            machine.add_coin(machine.event)
            machine.go_to_state('add_coins')


class AddCoinsState(State):
    """Accept coins until product selected or RETURN pressed."""
    _NAME = "add_coins"

    def update(self, machine):
        if machine.event == "RETURN":
            print("Returning all coins...")
            machine.change_due = machine.amount
            machine.amount = 0
            machine.go_to_state('count_change')

        elif machine.event in machine.COINS:
            machine.add_coin(machine.event)

        elif machine.event in machine.PRODUCTS:
            price = machine.PRODUCTS[machine.event][1]
            if machine.amount >= price:
                machine.go_to_state('deliver_product')
            else:
                print(f"Need {price - machine.amount} more cents.")


class DeliverProductState(State):
    """Dispense the selected item."""
    _NAME = "deliver_product"

    def on_entry(self, machine):
        price = machine.PRODUCTS[machine.event][1]
        machine.change_due = machine.amount - price
        machine.amount = 0
        product_name = machine.PRODUCTS[machine.event][0]

        print(f"Buzz... Whir... Dispensing {product_name}!")

        # Servo movement (hardware only)
        if hardware_present:
            servo.min()
            sleep(0.5)
            servo.max()
            sleep(0.5)
            servo.mid()

        if machine.change_due > 0:
            machine.go_to_state('count_change')
        else:
            machine.go_to_state('waiting')


class CountChangeState(State):
    """Return remaining change."""
    _NAME = "count_change"

    def on_entry(self, machine):
        if machine.change_due > 0:
            print(f"Change due: ${machine.change_due / 100:.2f}")
            for coin in machine.coin_values:
                while machine.change_due >= coin:
                    print(f"Returning {coin} cents")
                    machine.change_due -= coin
                    sleep(0.1)
        print("Transaction complete. Thank you!")
        machine.go_to_state('waiting')


# MAIN PROGRAM
if __name__ == "__main__":
    sg.theme('BluePurple')

    # Left column for coins
    coin_col = [[sg.Text("ENTER COINS", font=("Helvetica", 18))]]
    for coin in VendingMachine.COINS:
        coin_col.append([sg.Button(coin, font=("Helvetica", 16))])

    # Right column for products
    select_col = [[sg.Text("SELECT ITEM", font=("Helvetica", 18))]]
    for item in VendingMachine.PRODUCTS:
        select_col.append([sg.Button(item, font=("Helvetica", 16))])

    # Add return + amount display
    layout = [
        [sg.Column(coin_col), sg.VSeparator(), sg.Column(select_col)],
        [sg.Button("RETURN", font=("Helvetica", 14))],
        [sg.Text("Amount Entered: $0.00", key='-AMOUNT-', font=("Helvetica", 14))]
    ]

    window = sg.Window('Vending Machine', layout)

    # Machine + states
    vending = VendingMachine()
    vending.add_state(WaitingState())
    vending.add_state(AddCoinsState())
    vending.add_state(DeliverProductState())
    vending.add_state(CountChangeState())
    vending.go_to_state('waiting')

    # Link physical button
    if hardware_present:
        button.when_pressed = vending.button_action

    # GUI event loop
    while True:
        event, values = window.read(timeout=10)

        if event == sg.WIN_CLOSED or event == 'Exit':
            break

        if event != '__TIMEOUT__':
            vending.event = event
            vending.update()
            window['-AMOUNT-'].update(f"Amount Entered: ${vending.amount / 100:.2f}")

    window.close()
    print("Normal exit")

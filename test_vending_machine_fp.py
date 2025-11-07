"""
PyTest file for Vending Machine Project
Student: Faizan Patel
"""

import pytest
from vending_machine_fp import VendingMachine, WaitingState, AddCoinsState, DeliverProductState, CountChangeState

def test_coin_addition():
    vm = VendingMachine()
    vm.add_state(WaitingState())
    vm.add_state(AddCoinsState())
    vm.add_state(DeliverProductState())
    vm.add_state(CountChangeState())
    vm.go_to_state('waiting')

    # Add a loonie and check amount
    vm.event = '1'
    vm.update()
    assert vm.amount == 100

def test_product_purchase():
    vm = VendingMachine()
    vm.add_state(WaitingState())
    vm.add_state(AddCoinsState())
    vm.add_state(DeliverProductState())
    vm.add_state(CountChangeState())
    vm.go_to_state('waiting')

    # Add enough money and buy product
    vm.event = '2'
    vm.update()
    vm.event = 'item2'
    vm.amount = 200
    vm.update()
    assert vm.state.name in ['deliver_product', 'count_change', 'waiting']

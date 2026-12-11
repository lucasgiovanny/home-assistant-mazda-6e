"""Coordinator polling tests."""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

from custom_components.mazda_6e.coordinator import Mazda6eCoordinator


def make_coordinator(*statuses):
    coordinator = object.__new__(Mazda6eCoordinator)
    vehicle = SimpleNamespace(vehicle_id=1, functions=set())
    coordinator.api = SimpleNamespace(
        async_get_vehicles=AsyncMock(return_value=[vehicle]),
        async_get_vehicle_status=AsyncMock(side_effect=list(statuses)),
    )
    coordinator._function_config = {1: set()}
    coordinator._last_vehicle_status = {}
    coordinator.trips = {}
    coordinator.charges = {}
    coordinator.data = None
    coordinator._track_trip = MagicMock()
    coordinator._track_charge = MagicMock()
    return coordinator


def poll(coordinator):
    coordinator.data = asyncio.new_event_loop().run_until_complete(coordinator._async_update_data())
    return coordinator.data[1]["status"]


def test_an_empty_status_keeps_the_previous_one():
    good = {"vehicleStatus": {"soc": 52, "totalMileage": 1000}, "door": {"trunk": 0}}
    coordinator = make_coordinator(good, {}, None)

    assert poll(coordinator) is good
    assert poll(coordinator) is good
    assert poll(coordinator) is good
    assert coordinator._track_trip.call_count == 1


def test_an_empty_first_status_is_passed_through():
    coordinator = make_coordinator({})

    assert poll(coordinator) == {}

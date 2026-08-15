import pytest
from ai_warehouse_robot.config import WarehouseConfig
from ai_warehouse_robot.interface.hri import HumanRobotInteraction
from ai_warehouse_robot.interface.fleet_manager import FleetManager
from ai_warehouse_robot.tasks import RobotTask


@pytest.mark.asyncio
async def test_hri_command_parsing_and_fleet_management():
    config = WarehouseConfig(robot_id="agv_101")
    hri = HumanRobotInteraction(config=config)
    fleet = FleetManager(config=config)

    task = await hri.parse_command("RACK_C05")
    assert task.destination_rack == "RACK_C05"

    assigned = await fleet.assign_task("agv_101", task)
    assert assigned is True

    await fleet.update_robot_status("agv_101", "NAVIGATING")
    assert fleet.statuses["agv_101"] == "NAVIGATING"

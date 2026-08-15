import pytest
from ai_warehouse_robot.config import WarehouseConfig
from ai_warehouse_robot.tasks import RobotTask
from ai_warehouse_robot.orchestrator import AIWarehouseRobot


@pytest.mark.asyncio
async def test_warehouse_e2e_transport_flow():
    config = WarehouseConfig(robot_id="agv_202")
    app = AIWarehouseRobot(config=config)

    task = RobotTask(task_id="transport_task_99", destination_rack="RACK_ZONE_F")
    await app._container.task_queue().enqueue(task)
    await app.run(max_loops=1)

    events = app._data_engine.events
    assert len(events) == 1
    assert events[0].event_type == "transport_complete"
    assert events[0].payload["destination"] == "RACK_ZONE_F"

    fleet_status = app._container.fleet_manager().statuses.get("agv_202")
    assert fleet_status in ["COMPLETED", "OFFLINE"]

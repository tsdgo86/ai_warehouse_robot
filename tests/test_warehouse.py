import pytest
import asyncio
from ai_warehouse_robot.config import WarehouseConfig
from ai_warehouse_robot.tasks import RobotTask
from ai_warehouse_robot.orchestrator import AIWarehouseRobot


@pytest.mark.asyncio
async def test_warehouse_orchestrator():
    config = WarehouseConfig(robot_id="agv_101")
    app = AIWarehouseRobot(config=config)

    task = RobotTask(task_id="trans_01", destination_rack="RACK_C05")
    await app._container.task_queue().enqueue(task)
    await app.run(max_loops=1)

    events = app._container.data_engine().events
    assert len(events) == 1
    assert events[0].event_type == "transport_complete"

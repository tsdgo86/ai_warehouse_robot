from typing import Any
from robot_base.interface.base_hri import BaseHRI
from robot_base.core.base_task import BaseTask
from ai_warehouse_robot.tasks import RobotTask


class HumanRobotInteraction(BaseHRI):
    def __init__(self, config: Any):
        self.config = config

    async def parse_command(self, raw_input: str) -> BaseTask:
        return RobotTask(
            task_id=f"task_hri_{hash(raw_input) % 10000}",
            destination_rack=raw_input if raw_input else "RACK_DEFAULT"
        )

    async def request_confirmation(self, task: BaseTask) -> bool:
        return True

    async def handle_stop_command(self) -> None:
        pass

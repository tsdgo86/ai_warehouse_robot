from typing import List, Dict, Any
from robot_base.interface.base_fleet_manager import BaseFleetManager
from robot_base.core.base_task import BaseTask


class FleetManager(BaseFleetManager):
    def __init__(self, config: Any):
        self.config = config
        self.statuses: Dict[str, str] = {}

    async def get_available_robots(self) -> List[str]:
        return ["agv_101", "agv_102", "amr_201"]

    async def assign_task(self, robot_id: str, task: BaseTask) -> bool:
        self.statuses[robot_id] = f"ASSIGNED:{task.task_id}"
        return True

    async def update_robot_status(self, robot_id: str, status: str) -> None:
        self.statuses[robot_id] = status

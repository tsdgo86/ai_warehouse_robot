from typing import Any
from robot_base.control.base_controller import BaseController
from robot_base.core.base_state import BaseState


class RobotController(BaseController):
    def __init__(self, config: Any):
        self.config = config
        self.current_location = {"grid_x": 0, "grid_y": 0}

    async def send_command(self, motion_command: Any) -> None:
        if hasattr(motion_command, "target_pose"):
            self.current_location = motion_command.target_pose

    async def monitor_execution_feedback(self) -> BaseState:
        return BaseState(timestamp="100.0", robot_id=getattr(self.config, "robot_id", "agv_101"))

    async def emergency_stop(self) -> None:
        pass

from robot_base.core.base_task import BaseTask


class RobotTask(BaseTask):
    task_id: str
    task_type: str = "payload_transport"
    destination_rack: str = "RACK_B12"

    def is_valid(self) -> bool:
        return len(self.task_id) > 0

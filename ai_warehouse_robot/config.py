from robot_base.core.base_orchestrator import BaseConfig
from robot_base.core.base_task import BaseTask


class WarehouseConfig(BaseConfig):
    max_payload_kg: float = 100.0
    fleet_server_url: str = "http://fleet-manager:8080"


class RobotTask(BaseTask):
    task_id: str
    task_type: str = "payload_transport"
    destination_rack: str = "RACK_B12"

    def is_valid(self) -> bool:
        return len(self.task_id) > 0

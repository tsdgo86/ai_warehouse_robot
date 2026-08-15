from typing import Dict, Any
from dependency_injector import containers, providers
import time

from robot_base.core.base_orchestrator import BaseRobotApplication, BaseTask, BaseEvent
from robot_base.core.container import TaskQueue, EventBus

from ai_warehouse_robot.config import WarehouseConfig
from ai_warehouse_robot.tasks import RobotTask
from ai_warehouse_robot.interface.hri import HumanRobotInteraction
from ai_warehouse_robot.interface.fleet_manager import FleetManager
from ai_warehouse_robot.perception.sensor_system import SensorSystem
from ai_warehouse_robot.perception.ai_vision import AIVision
from ai_warehouse_robot.planning.planner import Planner
from ai_warehouse_robot.control.robot_controller import RobotController
from ai_warehouse_robot.safety.safety_runtime import SafetyRuntime
from ai_warehouse_robot.simulation.digital_twin import WarehouseDigitalTwin
from ai_warehouse_robot.data.data_engine import DataEngine


class WarehouseContainer(containers.Container):
    config = providers.Configuration()

    hri = providers.Singleton(HumanRobotInteraction, config=config)
    fleet_manager = providers.Singleton(FleetManager, config=config)
    perception = providers.Singleton(SensorSystem, config=config)
    ai_vision = providers.Singleton(AIVision, config=config)
    planner = providers.Singleton(Planner, config=config)
    controller = providers.Singleton(RobotController, config=config)
    safety_runtime = providers.Singleton(SafetyRuntime, config=config)
    digital_twin = providers.Singleton(WarehouseDigitalTwin, config=config)
    data_engine = providers.Singleton(DataEngine, config=config)
    task_queue = providers.Singleton(TaskQueue)
    event_bus = providers.Singleton(EventBus)


class AIWarehouseRobot(BaseRobotApplication):
    """Concrete Orchestrator for AI Warehouse Robot."""

    def __init__(self, config: WarehouseConfig):
        self.warehouse_config = config
        super().__init__(config)

    def _build_container(self) -> containers.Container:
        container = WarehouseContainer()
        container.data_engine.reset()
        container.task_queue.reset()
        container.event_bus.reset()
        container.fleet_manager.reset()
        container.config.from_dict(self.warehouse_config.model_dump())
        return container

    async def initialize_modules(self) -> None:
        await self._container.fleet_manager().update_robot_status(self.config.robot_id, "IDLE")

    async def execute_task(self, task: RobotTask) -> BaseEvent:
        robot_id = self.config.robot_id

        # Step 1: Assign Task & Update Status in Fleet Manager
        await self._container.fleet_manager().assign_task(robot_id, task)
        await self._container.fleet_manager().update_robot_status(robot_id, "NAVIGATING")

        # Step 2: Perception & Alignment Scan
        sensor_data = await self._container.perception().read_sensors()
        detections = await self._container.perception().detect_objects(sensor_data)
        rack_target = await self._container.ai_vision().estimate_object_pose(detections[0])

        # Step 3: Navigation Planning
        navigation_plan = await self._container.planner().create_plan(task, rack_target)

        # Step 4: Safety Check
        is_safe = await self._container.safety_runtime().approve_action(navigation_plan)
        if not is_safe:
            await self._container.fleet_manager().update_robot_status(robot_id, "SAFETY_STOP")
            return BaseEvent(
                event_id=f"fail_{task.task_id}",
                event_type="safety_halt",
                timestamp=str(time.time()),
                robot_id=robot_id,
                payload={"reason": "safety_check_failed"}
            )

        # Step 5: Execution & Fleet Completion Signal
        await self._container.controller().send_command(navigation_plan)
        await self._container.fleet_manager().update_robot_status(robot_id, "COMPLETED")

        # Step 6: Log Event
        return BaseEvent(
            event_id=f"evt_{task.task_id}",
            event_type="transport_complete",
            timestamp=str(time.time()),
            robot_id=robot_id,
            payload={
                "destination": task.destination_rack,
                "target_location": rack_target
            }
        )

    async def shutdown(self) -> None:
        await self._container.fleet_manager().update_robot_status(self.config.robot_id, "OFFLINE")
        await self._container.controller().emergency_stop()

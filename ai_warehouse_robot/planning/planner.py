from typing import Any, Dict, List
from robot_base.planning.base_planner import BasePlanner
from robot_base.planning.base_motion_plan import BaseMotionPlan


class Planner(BasePlanner):
    def __init__(self, config: Any):
        self.config = config

    async def create_plan(self, task: Any, world_state: Any) -> BaseMotionPlan:
        dest = getattr(task, "destination_rack", "DEFAULT_RACK")
        return BaseMotionPlan(
            plan_id=f"plan_nav_{dest}",
            target_pose={"rack_id": dest, "grid_x": 12, "grid_y": 8},
            waypoints=[
                {"grid_x": 0, "grid_y": 0},
                {"grid_x": 6, "grid_y": 4},
                {"grid_x": 12, "grid_y": 8}
            ]
        )

    async def validate_plan(self, plan: BaseMotionPlan, collision_checker: Any) -> bool:
        return plan is not None and len(plan.waypoints) > 0

    async def optimize_trajectory(self, plan: BaseMotionPlan) -> BaseMotionPlan:
        return plan

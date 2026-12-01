"""Domain decision for a creator asset delivery cutover."""

from dataclasses import dataclass
from typing import Any

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class CreatorRequest:
    user_id: str
    asset_id: str
    subscriber_message: str
    content_job: str


@dataclass(frozen=True)
class DeliveryPlan:
    cohort: str
    delivery: str
    jobs: tuple[str, ...]


def plan_delivery(request: CreatorRequest, flag_value: Any) -> DeliveryPlan:
    cohort = "variant" if str(flag_value).lower() in {"variant", "true", "1"} else "control"
    if cohort == "variant":
        return DeliveryPlan(cohort, f"signed-download:{request.asset_id}",
                            (f"subscriber-update:{request.subscriber_message}", f"process-content:{request.content_job}"))
    return DeliveryPlan(cohort, f"incumbent-delivery:{request.asset_id}", ())


def assign_and_plan(client: InfraiClient, request: CreatorRequest, flag_key: str) -> DeliveryPlan:
    client.user(request.user_id)
    assignment = client.flag_value(flag_key, request.user_id)
    return plan_delivery(request, assignment)


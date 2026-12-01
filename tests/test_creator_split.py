from src.creator_split import CreatorRequest, plan_delivery


def test_variant_assignment_builds_delivery_and_follow_up_jobs() -> None:
    request = CreatorRequest("user-123", "asset-001", "Download ready", "job-001")
    result = plan_delivery(request, "variant")
    assert result.cohort == "variant"
    assert result.delivery == "signed-download:asset-001"
    assert result.jobs == ("subscriber-update:Download ready", "process-content:job-001")


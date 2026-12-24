import pytest
from taskflow.analytics import AnalyticsService
from taskflow.events import EventBus
from taskflow.exceptions import StorageError, TaskNotFoundError, ValidationError
from taskflow.manager import TaskManager


class FakeStorage:
    def __init__(self, fail_on_save: bool = False):
        self.data = []
        self.fail = fail_on_save

    def load_all(self):
        return list(self.data)

    def save_all(self, tasks):
        if self.fail:
            raise StorageError("Disk full")
        self.data = list(tasks)
        return True


@pytest.mark.parametrize("bad_title", ["", "   ", "ab"])
def test_add_invalid_title_raises(bad_title):
    mgr = TaskManager(FakeStorage(), EventBus())
    with pytest.raises(ValidationError):
        mgr.add_task(bad_title, 2)


def test_complete_nonexistent_raises():
    mgr = TaskManager(FakeStorage(), EventBus())
    with pytest.raises(TaskNotFoundError):
        mgr.complete_task(999)


def test_crud_and_analytics():
    mgr = TaskManager(FakeStorage(), EventBus())
    analytics = AnalyticsService()
    assert analytics.summary([])["rate"] == 0.0

    t = mgr.add_task("Изучить модули", 3)
    assert t.id == 1
    mgr.complete_task(1)
    assert analytics.summary(mgr.get_all())["rate"] == 100.0

    mgr.delete_task(1)
    assert len(mgr.get_all()) == 0

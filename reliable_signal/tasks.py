from collections.abc import Mapping
from django.tasks import task
from .utils import qualname_to_callable


@task()
def execute_task_signal_receiver(*, receiver_qualname: str, named: Mapping[str, object]) -> None:
    receiver = qualname_to_callable(receiver_qualname)
    receiver(signal=None, sender=None, **named)

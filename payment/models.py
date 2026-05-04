from django.db import models, transaction
from . import signals


class Error(Exception):
    pass

class StateError(Exception):
    pass

class PaymentProcess(models.Model):
    amount = models.BigIntegerField()
    status = models.CharField(max_length=20)

    @classmethod
    def create(cls, *, amount: int):
        assert amount > 0
        return cls.objects.create(amount=amount, status='initiated')

    @classmethod
    def set_status(cls, id: int, *, succeeded: bool):
        with transaction.atomic():
            payment_process = cls.objects.select_for_update().get(id=id)
            if payment_process.status not in {'initiated'}:
                raise StateError()
            if succeeded:
                payment_process.status = 'succeeded'
            else:
                payment_process.status = 'failed'
            payment_process.save()

        signals.payment_process_completed.send_reliable(
            sender=None,
            payment_process_id=payment_process.id,
        )

        return payment_process

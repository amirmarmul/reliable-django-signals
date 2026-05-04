from django.db import models, transaction
from django.dispatch import receiver
from payment.models import PaymentProcess

import payment.signals

class Order(models.Model):
    payment_process = models.ForeignKey(PaymentProcess, on_delete=models.PROTECT)
    amount = models.BigIntegerField()
    status = models.CharField(max_length=20)

    @classmethod
    def create(cls, *, amount: int):
        assert amount > 0
        with transaction.atomic():
            payment_process = PaymentProcess.create(amount=amount)
            order = cls.objects.create(
                payment_process=payment_process,
                amount=amount,
                status='pending_payment',
            )
        return order

    @staticmethod
    @receiver(payment.signals.payment_process_completed, dispatch_uid='1da6190f-0cf1-45e1-8481-0d1e27bf6e6f')
    def on_payment_completed(payment_process_id: int, *args, **kwargs):
        with transaction.atomic():
            try:
                order = (
                    Order.objects
                    .select_related('payment_process')
                    .select_for_update()
                    .get(payment_process_id=payment_process_id)
                )
            except Order.DoesNotExist:
                return None


            if order.status not in {'pending_payment'}:
                return order

            match order.payment_process.status:
                case 'succeeded':
                    order.status = 'completed'
                case 'failed':
                    order.status = 'cancelled'
                case 'initiated':
                    assert False, f'Unexpected payment process status: "{order.payment_process.status}"'

            order.save()

        return order

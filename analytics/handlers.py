from django.dispatch import receiver
from payment.models import PaymentProcess

import payment.signals


@receiver(payment.signals.payment_process_completed, dispatch_uid='a4e3cd9c-1314-40c1-8251-955c20dd5d93')
def on_payment_process_completed(payment_process_id: int, *args, **kwargs):
    status = PaymentProcess.objects.values_list('status', flat=True).get(id=payment_process_id)
    print(f'payment_process:{status}')

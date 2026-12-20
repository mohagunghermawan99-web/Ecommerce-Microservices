from django.db import models

class Pembayaran(models.Model):
    pesanan_id = models.IntegerField()
    metode_pembayaran = models.CharField(max_length=50)
    nominal = models.DecimalField(max_digits=12, decimal_places=2)
    status_bayar = models.CharField(max_length=20, default="SUCCESS")
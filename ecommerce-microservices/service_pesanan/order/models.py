from django.db import models

class Pesanan(models.Model):
    user_id = models.IntegerField()
    produk_id = models.IntegerField()
    jumlah = models.IntegerField()
    total_harga = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, default="PENDING")
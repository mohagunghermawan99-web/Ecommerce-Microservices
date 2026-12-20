from django.db import models

class Produk(models.Model):
    nama_produk = models.CharField(max_length=100)
    deskripsi = models.TextField(blank=True, default="")
    harga = models.DecimalField(max_digits=12, decimal_places=2)
    stok = models.IntegerField(default=0)

# Create your models here.

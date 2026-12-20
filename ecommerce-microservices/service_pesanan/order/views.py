import time
import requests
from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Pesanan

class PesananSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pesanan
        fields = '__all__'

@api_view(['GET', 'POST'])
def pesanan_list(request):
    start_time = time.time()
    trace_id = request.headers.get('X-Trace-ID', 'no-trace')

    if request.method == 'GET':
        pesanan = Pesanan.objects.all()
        return Response(PesananSerializer(pesanan, many=True).data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        produk_id = request.data.get('produk_id')
        jumlah = int(request.data.get('jumlah', 1))

        # Komunikasi antar-service: Cek data produk ke Service Katalog (Port 8001)
        resp = requests.get(
            f"http://127.0.0.1:8021/produk/{produk_id}",
            headers={"X-Trace-ID": trace_id}
        )
        if resp.status_code != 200:
            return Response({"error": "Produk tidak ditemukan di Katalog"}, status=status.HTTP_400_BAD_REQUEST)

        produk_data = resp.json()
        total_harga = float(produk_data['harga']) * jumlah

        pesanan = Pesanan.objects.create(
            user_id=request.user.id,
            produk_id=produk_id,
            jumlah=jumlah,
            total_harga=total_harga,
            status="PENDING"
        )
        print(f"[METRIC][Pesanan] Trace={trace_id} | POST /pesanan | Status=201 | Latency={(time.time()-start_time)*1000:.2f}ms")
        return Response(PesananSerializer(pesanan).data, status=status.HTTP_201_CREATED)

@api_view(['GET', 'PUT', 'DELETE'])
def pesanan_detail(request, pk):
    trace_id = request.headers.get('X-Trace-ID', 'no-trace')
    try:
        pesanan = Pesanan.objects.get(pk=pk)
    except Pesanan.DoesNotExist:
        print(f"[METRIC][Pesanan] Trace={trace_id} | {request.method} /pesanan/{pk} | Status=404")
        return Response({"error": "Pesanan tidak ditemukan"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(PesananSerializer(pesanan).data, status=status.HTTP_200_OK)
    elif request.method == 'PUT':
        serializer = PesananSerializer(pesanan, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        pesanan.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
import time
import requests
from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Pembayaran

class PembayaranSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pembayaran
        fields = '__all__'

@api_view(['GET', 'POST'])
def pembayaran_list(request):
    start_time = time.time()
    trace_id = request.headers.get('X-Trace-ID', 'no-trace')

    if request.method == 'GET':
        data = Pembayaran.objects.all()
        return Response(PembayaranSerializer(data, many=True).data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        pesanan_id = request.data.get('pesanan_id')
        
        # Komunikasi antar-service: Validasi pesanan ke Service Pesanan (Port 8002)
        resp = requests.get(
            f"http://127.0.0.1:8022/pesanan/{pesanan_id}",
            headers={
                "Authorization": request.headers.get("Authorization"),
                "X-Trace-ID": trace_id
            }
        )
        if resp.status_code != 200:
            return Response({"error": "Pesanan tidak ditemukan"}, status=status.HTTP_400_BAD_REQUEST)

        pembayaran = Pembayaran.objects.create(
            pesanan_id=pesanan_id,
            metode_pembayaran=request.data.get('metode_pembayaran', 'TRANSFER'),
            nominal=request.data.get('nominal', resp.json()['total_harga']),
            status_bayar="SUCCESS"
        )
        print(f"[METRIC][Pembayaran] Trace={trace_id} | POST /pembayaran | Status=201 | Latency={(time.time()-start_time)*1000:.2f}ms")
        return Response(PembayaranSerializer(pembayaran).data, status=status.HTTP_201_CREATED)

@api_view(['GET', 'DELETE'])
def pembayaran_detail(request, pk):
    try:
        pembayaran = Pembayaran.objects.get(pk=pk)
    except Pembayaran.DoesNotExist:
        return Response({"error": "Pembayaran tidak ditemukan"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(PembayaranSerializer(pembayaran).data, status=status.HTTP_200_OK)
    elif request.method == 'DELETE':
        pembayaran.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['PUT'])
def pembayaran_status(request, pk):
    try:
        pembayaran = Pembayaran.objects.get(pk=pk)
    except Pembayaran.DoesNotExist:
        return Response({"error": "Pembayaran tidak ditemukan"}, status=status.HTTP_404_NOT_FOUND)

    pembayaran.status_bayar = request.data.get('status_bayar', pembayaran.status_bayar)
    pembayaran.save()
    return Response(PembayaranSerializer(pembayaran).data, status=status.HTTP_200_OK)
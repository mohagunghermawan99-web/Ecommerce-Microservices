import time
from rest_framework import serializers, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Produk

class ProdukSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produk
        fields = '__all__'

@api_view(['GET', 'POST'])
def produk_list(request):
    start_time = time.time()
    trace_id = request.headers.get('X-Trace-ID', 'no-trace')
    
    if request.method == 'GET':
        produk = Produk.objects.all()
        serializer = ProdukSerializer(produk, many=True)
        print(f"[METRIC][Katalog] Trace={trace_id} | GET /produk | Status=200 | Latency={(time.time()-start_time)*1000:.2f}ms")
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        serializer = ProdukSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            print(f"[METRIC][Katalog] Trace={trace_id} | POST /produk | Status=201 | Latency={(time.time()-start_time)*1000:.2f}ms")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def produk_detail(request, pk):
    start_time = time.time()
    trace_id = request.headers.get('X-Trace-ID', 'no-trace')
    try:
        produk = Produk.objects.get(pk=pk)
    except Produk.DoesNotExist:
        print(f"[METRIC][Katalog] Trace={trace_id} | {request.method} /produk/{pk} | Status=404")
        return Response({"error": "Produk tidak ditemukan"}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(ProdukSerializer(produk).data, status=status.HTTP_200_OK)
    elif request.method == 'PUT':
        serializer = ProdukSerializer(produk, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        produk.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
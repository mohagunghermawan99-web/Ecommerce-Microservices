import time
import uuid
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Peta routing tujuan service
SERVICE_ROUTES = {
    'produk': 'http://127.0.0.1:8021',
    'pesanan': 'http://127.0.0.1:8022',
    'pembayaran': 'http://127.0.0.1:8023',
}

# Penyimpan 5 Metrik Observability sederhana di memori
METRICS = {
    "total_requests": 0,
    "success_2xx": 0,
    "client_error_4xx": 0,
    "server_error_5xx": 0,
    "total_latency_ms": 0.0,
    "recent_traces": []
}

@csrf_exempt
def proxy_request(request, path):
    start_time = time.time()
    METRICS["total_requests"] += 1

    # Tentukan service tujuan berdasarkan awalan URL
    prefix = path.split('/')[0]
    target_base = SERVICE_ROUTES.get(prefix)
    if not target_base:
        METRICS["client_error_4xx"] += 1
        return JsonResponse({"error": "Route tidak ditemukan di API Gateway"}, status=404)

    # Buat Trace ID unik untuk melacak perjalanan request antar-service
    trace_id = str(uuid.uuid4())[:8]
    headers = {"X-Trace-ID": trace_id}
    if "Authorization" in request.headers:
        headers["Authorization"] = request.headers["Authorization"]
    if request.content_type:
        headers["Content-Type"] = request.content_type

    target_url = f"{target_base}/{path}"
    try:
        resp = requests.request(
            method=request.method,
            url=target_url,
            headers=headers,
            data=request.body,
            params=request.GET
        )
        latency = round((time.time() - start_time) * 1000, 2)
        METRICS["total_latency_ms"] += latency

        if 200 <= resp.status_code < 300:
            METRICS["success_2xx"] += 1
        elif 400 <= resp.status_code < 500:
            METRICS["client_error_4xx"] += 1
        else:
            METRICS["server_error_5xx"] += 1

        METRICS["recent_traces"].append({
            "trace_id": trace_id,
            "route": f"{request.method} /{path}",
            "target_service": prefix,
            "status_code": resp.status_code,
            "latency_ms": latency
        })

        if resp.status_code == 204 or not resp.content:
            return JsonResponse({}, status=resp.status_code)
        return JsonResponse(resp.json(), status=resp.status_code, safe=False)

    except requests.exceptions.ConnectionError:
        METRICS["server_error_5xx"] += 1
        return JsonResponse({"error": f"Service {prefix} sedang mati/tidak terjangkau"}, status=502)

def observability_dashboard(request):
    avg_latency = round(METRICS["total_latency_ms"] / METRICS["total_requests"], 2) if METRICS["total_requests"] > 0 else 0
    return JsonResponse({
        "5_metrik_observability": {
            "1_total_requests": METRICS["total_requests"],
            "2_success_responses_2xx": METRICS["success_2xx"],
            "3_client_errors_4xx": METRICS["client_error_4xx"],
            "4_server_errors_5xx": METRICS["server_error_5xx"],
            "5_average_latency_ms": avg_latency
        },
        "trace_perjalanan_request": METRICS["recent_traces"][-10:]
    })
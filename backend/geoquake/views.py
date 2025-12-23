from django.shortcuts import render
from pathlib import Path
import json
from django.http import JsonResponse

def apidoc_view(request):
    return render(request, "index.html")

def openapi_json(request):
    """
    Serves the OpenAPI specification for Swagger UI.
    """
    spec_path = Path(__file__).resolve().parent / "apidoc" / "openapi.json"
    with open(spec_path) as f:
        return JsonResponse(json.load(f))

def hello_world(request):
    return JsonResponse({"message": "Hello GeoQuake"})
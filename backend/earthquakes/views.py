from django.shortcuts import render
from django.http import JsonResponse
from .services import fetch_and_store_earthquakes_data
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def fetch_earthquake(request):
    if request.method != "POST":
        return JsonResponse(
            {
                "error":"POST only"
            },
            status = 405
        )
    
    count = fetch_and_store_earthquakes_data()

    return JsonResponse(
        {
            "status":"success",
            "message":"new records have been saved to DB",
            "new_records":count,
        },
        status = 201
    )

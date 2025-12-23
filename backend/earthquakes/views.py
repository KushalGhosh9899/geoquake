from django.shortcuts import render
from django.http import JsonResponse
from .services import fetch_and_store_earthquakes_data
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from .models import Earthquake
from django.contrib.gis.geos import Point
from django.contrib.gis.measure import D
from django.contrib.gis.db.models.functions import Distance
from django.db.models import Count, Min, Max, Avg
from django.db.models.functions import TruncDate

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

def list_earthquakes(request):
    """
    List earthquakes with optional filters:
    - start_date, end_date (YYYY-MM-DD)
    - min_magnitude, max_magnitude
    - region keyword
    - page, size for pagination

    USAGE [GET] /api/earthquake/?start_date=2025-12-18&end_date=2025-12-19&min_magnitude=4&region=Ambon
    
    [Optional] ?page=1&size=10

    """
    qs = Earthquake.objects.all()

    # Date range filter
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    if start_date:
        qs = qs.filter(datetime__date__gte=start_date)
    if end_date:
        qs = qs.filter(datetime__date__lte=end_date)

    # Magnitude filter
    min_mag = request.GET.get('min_magnitude')
    max_mag = request.GET.get('max_magnitude')
    if min_mag:
        qs = qs.filter(magnitude__gte=float(min_mag))
    if max_mag:
        qs = qs.filter(magnitude__lte=float(max_mag))

    # Region filter
    region = request.GET.get('region')
    if region:
        qs = qs.filter(region__icontains=region)

    # Pagination
    page = int(request.GET.get('page', 1))
    size = int(request.GET.get('size', 20))
    paginator = Paginator(qs, size)
    page_obj = paginator.get_page(page)

    # Prepare response
    results = []
    for eq in page_obj:
        results.append({
            "datetime": eq.datetime.isoformat(),
            "latitude": eq.latitude,
            "longitude": eq.longitude,
            "magnitude": eq.magnitude,
            "depth": eq.depth,
            "region": eq.region,
            "notes": eq.notes,
        })

    return JsonResponse({
        "count": paginator.count,
        "page": page,
        "size": size,
        "results": results
    })

def nearby_earthquakes(request):
    """
    Retrieve earthquakes occurring within a given radius from a geographic point.

    Query Parameters:
        lat (float): Latitude of the reference point (required).
        lon (float): Longitude of the reference point (required).
        radius_km (float): Search radius in kilometers (optional, default=50).
        min_magnitude (float): Minimum earthquake magnitude filter (optional).
        page (int): Page number for pagination (optional, default=1).
        size (int): Number of results per page (optional, default=20).

    Example:
        GET /api/earthquake/nearby/?lat=-6.2&lon=106.8&radius_km=100&min_magnitude=4
    """
    lat = float(request.GET["lat"])
    lon = float(request.GET["lon"])
    radius = float(request.GET.get("radius", 50))  # km

    user_point = Point(lon, lat, srid=4326)

    qs = (
        Earthquake.objects
        .filter(location__distance_lte=(user_point, D(km=radius)))
        .annotate(distance=Distance("location", user_point))
        .order_by("distance")
    )

    results = [
        {
            "datetime": eq.datetime.isoformat(),
            "latitude": eq.latitude,
            "longitude": eq.longitude,
            "magnitude": eq.magnitude,
            "depth": eq.depth,
            "region": eq.region,
            "distance_km": round(eq.distance.km, 2),
        }
        for eq in qs
    ]

    return JsonResponse({
        "count": len(results),
        "results": results,
    })

def earthquake_stats(request):
    """
    Return aggregated earthquake statistics with optional filters and grouping.

    Endpoint:
        GET /api/earthquake/stats/

    Query Parameters (all optional):
        start_date (YYYY-MM-DD):
            Filter earthquakes occurring on or after this date.

        end_date (YYYY-MM-DD):
            Filter earthquakes occurring on or before this date.

        group_by:
            Aggregation grouping option.
            Allowed values:
                - "day"    : Group statistics by occurrence date (YYYY-MM-DD)

    Example Requests:
        /api/earthquake/stats/
        /api/earthquake/stats/?start_date=2025-12-01&end_date=2025-12-31
        /api/earthquake/stats/?group_by=day
    """

    qs = Earthquake.objects.all()

    start_date = request.GET.get("start_date")
    end_date = request.GET.get("end_date")

    if start_date:
        qs = qs.filter(datetime__date__gte=start_date)

    if end_date:
        qs = qs.filter(datetime__date__lte=end_date)

    # Overall summary statistics
    summary = qs.aggregate(
        total=Count("id"),
        min_magnitude=Min("magnitude"),
        max_magnitude=Max("magnitude"),
        avg_magnitude=Avg("magnitude"),
    )

    # Optional grouping
    group_by = request.GET.get("group_by")
    grouped = None

    if group_by == "day":
        grouped = (
            qs.annotate(day=TruncDate("datetime"))
              .values("day")
              .annotate(
                  count=Count("id"),
                  min_mag=Min("magnitude"),
                  max_mag=Max("magnitude"),
                  avg_mag=Avg("magnitude"),
              )
              .order_by("day")
        )

    response = {
        "summary": summary
    }

    if grouped is not None:
        response["grouped"] = list(grouped)

    return JsonResponse(response)
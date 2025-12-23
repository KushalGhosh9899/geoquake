from django.db import models
from django.contrib.gis.db import models as geomodels
from django.contrib.gis.geos import Point

# Create your models here.

class Earthquake(models.Model):
    datetime = models.DateTimeField()
    latitude = models.FloatField()
    longitude = models.FloatField()
    magnitude = models.FloatField()
    depth = models.FloatField()
    region = models.TextField()
    notes = models.TextField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)


    location = geomodels.PointField(
        geography=True,
        srid=4326,
        null=True,
        blank=True
    )

    def save(self, *args, **kwargs):
        if not self.location:
            self.location = Point(self.longitude, self.latitude)
        super().save(*args, **kwargs)

    class Meta:
        unique_together = (
            "datetime",
            "latitude", 
            "longitude",
            "magnitude",
        )
        indexes = [
            geomodels.Index(fields=["location"]),
        ]

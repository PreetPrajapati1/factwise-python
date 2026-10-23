from django.urls import path
from planner.views import api_dispatch

urlpatterns = [path("api/<str:resource>/<str:method>/", api_dispatch, name="api-dispatch")]

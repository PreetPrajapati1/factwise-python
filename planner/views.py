"""Thin Django JSON endpoint that delegates to the assessment API classes."""
import json
from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import csrf_exempt
from . import UserImplementation, TeamImplementation, ProjectBoardImplementation

API_CLASSES = {
    "users": UserImplementation,
    "teams": TeamImplementation,
    "boards": ProjectBoardImplementation,
}

@csrf_exempt
def api_dispatch(request, resource, method):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    api_class = API_CLASSES.get(resource)
    if api_class is None:
        return JsonResponse({"error": "Unknown resource"}, status=404)
    api = api_class()
    handler = getattr(api, method, None)
    if handler is None or method.startswith("_") or not callable(handler):
        return JsonResponse({"error": "Unknown API method"}, status=404)
    try:
        body = request.body.decode("utf-8") or "{}"
        # The concrete methods accept JSON strings, matching the base interface.
        result = handler(body) if method not in {"list_users", "list_teams"} else handler()
        if result is None:
            return JsonResponse({"result": None})
        return JsonResponse(json.loads(result), safe=not isinstance(json.loads(result), list))
    except (ValueError, TypeError, KeyError) as exc:
        return JsonResponse({"error": str(exc)}, status=400)

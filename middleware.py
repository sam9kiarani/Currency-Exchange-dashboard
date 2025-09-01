from django.shortcuts import redirect
from django.urls import reverse

class ProfileCompletionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            #Pages can be accessed without full profile
            allowed_paths = [
                reverse("profile"),
                reverse("logout"),
                reverse("success")
            ]
            if request.path not in allowed_paths:
                profile = getattr(request.user, "profile", None)
                if not profile or not profile.county or not profile.sub_county:
                    return redirect("profile")
        return self.get_response(request)
from .models import Profile


def site_preferences(request):
    theme = 'light'

    if request.user.is_authenticated:
        profile = Profile.objects.filter(
            user=request.user
        ).first()

        if profile:
            theme = profile.theme

    return {'site_theme': theme}
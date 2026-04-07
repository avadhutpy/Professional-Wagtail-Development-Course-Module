from wagtail.models import Page, Locale

# LINK blog\settings\base.py#site_settings
def site_settings(request):
    locale = Locale.objects.get(language_code=request.LANGUAGE_CODE)
    return {
        "navbar_pages" : Page.objects.live().in_menu().public().filter(locale=locale)
    }


# def site_settings(request):
#     return {
#         "my_name": "Slim Shady",
#     }
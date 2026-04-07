from django.db import models
from wagtail.images.models import Image, AbstractImage, AbstractRendition

# Create your models here.

class CustomImage(AbstractImage):
    caption = models.CharField(max_length=255, blank=True)
    admin_form_fields = Image.admin_form_fields + ('caption',)
    
    @property
    def default_alt_text(self):
        # Force editors to add specific alt text if description is empty.
        # Do not use image title which is typically derived from file name.
        return getattr(self, "description", None)

class CustomRendition(AbstractRendition):
    image = models.ForeignKey(CustomImage, on_delete=models.CASCADE, related_name='renditions')

    class Meta:
        unique_together = (
            ('image', 'filter_spec', 'focal_point_key'),
            )
        # From docs 
        # constraints = [
        #     models.UniqueConstraint(
        #         fields=("image", "filter_spec", "focal_point_key"),
        #         name="unique_rendition",
        #     )
        # ]


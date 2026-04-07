from django.db import models
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting, BaseGenericSetting
from wagtail.admin.panels import FieldPanel
from django.core.exceptions import ValidationError


# Create your models here.
@register_setting
class GenericFooterText(BaseGenericSetting):
    text = models.TextField(blank=True, null=True)
    privacy_page = models.ForeignKey(
        'wagtailcore.Page',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    panels = [
        FieldPanel('text'),
        FieldPanel('privacy_page'),
    ]
    
    
@register_setting
class SocialMediaLinks(BaseSiteSetting):
    facebook = models.URLField(blank=True, null=True)
    instagram = models.URLField(blank=True, null=True)
    
    def clean_facebook(self):
        if "facebook.com" not in self.facebook:
            raise ValidationError(" Check Url")
        return self.facebook
    
    def clean(self):
        super().clean()
        self.clean_facebook()
    
    
    panels = [
        FieldPanel('facebook'),
        FieldPanel('instagram'),
    ]
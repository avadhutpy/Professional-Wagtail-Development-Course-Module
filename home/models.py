from django.db import models
from wagtail.models import Page, Orderable
from wagtail.admin.panels import (
    FieldPanel,
    MultiFieldPanel,
    InlinePanel,
    PageChooserPanel,
    FieldRowPanel,
    HelpPanel,
    MultipleChooserPanel,
    TitleFieldPanel,
)
from wagtail.fields import RichTextField
from wagtail.images import get_image_model
from wagtail.documents import get_document_model
from django.core.exceptions import ValidationError
from modelcluster.fields import ParentalKey


class HomePageGalleryImage(Orderable):
    page = ParentalKey("home.HomePage", related_name="gallery_images", on_delete=models.CASCADE,)
    image = models.ForeignKey(
        get_image_model(),  # or "wagtailimages.Image"
        on_delete=models.SET_NULL,
        related_name="+",
        blank=True,
        null=True,
    )
    caption = models.CharField(blank=True, max_length=250, null=True)
    
    panels = [
        FieldPanel("image"),
        FieldPanel("caption"),
    ]



class HomePage(Page):
    """
    https://docs.wagtail.org/en/stable/reference/panels.html
    """

    # template = "app_name/class_name.html"
    # template = "home/home_page.html"
    max_count = 1
    subtitle = models.CharField(max_length=100, blank=True, null=True)
    body = RichTextField(blank=True)
    image = models.ForeignKey(
        get_image_model(),  # or "wagtailimages.Image"
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    custom_document = models.ForeignKey(
        get_document_model(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    cta_url = models.ForeignKey(
        "wagtailcore.Page",  # blogpages.BlogIndexPage
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    cta_external_url = models.URLField(blank=True, null=True)
    content_panels = Page.content_panels + [
        # FieldPanel("subtitle"),
        # TitleFieldPanel("subtitle", help_text="Subtitle appears below title", placeholder="Enter subtitle here",),
        HelpPanel(
            content="<strong>Help Panel </strong> Help panel goes here",
            heading="Note:",
        ),
        # FieldRowPanel(
        #     [
        #         PageChooserPanel(
        #             "cta_url",
        #             "blogpages.BlogDetailPage",
        #             help_text="Choose Blog Page",
        #             heading="Blog Page selection",
        #         ),
        #         FieldPanel(
        #             "cta_external_url",
        #             help_text="Enter external URL",
        #             heading="External URL",
        #         ),
        #     ],
        #     help_text="Select a page or external URL",
        #     heading="CTA",
        # ),
        MultiFieldPanel(
            [
                FieldPanel("subtitle"),
                HelpPanel(
                    content="<strong>Help Panel </strong> Help panel goes here",
                    heading="Note:",
                ),
                FieldRowPanel(
                    [
                        PageChooserPanel(
                            "cta_url",
                            "blogpages.BlogDetailPage",
                            help_text="Choose Blog Page",
                            heading="Blog Page selection",
                            classname="col-6",
                        ),
                        FieldPanel(
                            "cta_external_url",
                            help_text="Enter external URL",
                            heading="External URL",
                            classname="col-6",
                        ),
                    ],
                    help_text="Select a page or external URL",
                    heading="CTA",
                ),
            ],
            help_text="MutliFieldPanel",
            heading="MultiFieldPanel",
            classname="collapsed",
        ),
        # InlinePanel(
        #     "gallery_images",
        #     label="Gallery Images",
        #     min_num=2,
        #     max_num=5,
        # ),
        MultipleChooserPanel(
            "gallery_images",
            label="Gallery Images",
            min_num=2,
            max_num=5,
            chooser_field_name="image",
            icon="code",
        ),
        # FieldPanel("body"),
        # FieldPanel("image"),
        # FieldPanel("custom_document"),
        # FieldPanel("cta_url"),
        # FieldPanel("cta_external_url"),
    ]

    @property
    def get_cta_url(self):
        if self.cta_url:
            return self.cta_url.url
        elif self.cta_external_url:
            return self.cta_external_url
        else:
            return None

    def clean(self):
        super().clean()
        errors = {}
        if self.cta_url and self.cta_external_url:
            errors["cta_url"] = "Cannot use both cta_url and cta_external_url"
            errors["cta_external_url"] = "Cannot use both cta_url and cta_external_url"

        if errors:
            raise ValidationError(errors)

from django.db import models
from wagtail.models import Page
from wagtail.admin.panels import FieldPanel
from wagtail.fields import RichTextField, StreamField
from django.core.exceptions import ValidationError
from modelcluster.fields import ParentalKey
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase
from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock
from wagtail.documents.blocks import DocumentChooserBlock
from wagtail.snippets.blocks import SnippetChooserBlock


# Create your models here.


class BlogIndexPage(Page):
    """
    List of all blog posts.
    """

    max_count = 2
    parent_page_types = ["home.HomePage"]
    subpage_types = ["blogpages.BlogDetailPage"]

    subtitle = models.CharField(max_length=250)
    body = RichTextField(blank=True)

    content_panels = Page.content_panels + [
        FieldPanel("subtitle"),
        FieldPanel("body"),
    ]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request)
        # DEPRECATED --> BlogDetailPage.objects.live.public()
        context["blogpages"] = BlogDetailPage.objects.live()
        # context["MY_NAME_IS"] = "SLIM SHADY"
        return context


class BlogPageTags(TaggedItemBase):
    """
    1. https://django-taggit.readthedocs.io/en/latest/custom_tagging.html
        - TaggedItemBase -> Allows custom ForeignKeys to models.
        - Your intermediary model must be a subclass of taggit.models.TaggedItemBase with a foreign key to your content model named content_object.
    2. https://github.com/wagtail/django-modelcluster
        - django-modelcluster extends Django's foreign key relations to make this possible. It introduces a new type of relation, ParentalKey, where the related models are stored locally to the 'parent' model until the parent is explicitly saved. Up to that point, the related models can still be accessed through a subset of the QuerySet API.
    3. https://docs.wagtail.org/en/stable/advanced_topics/tags.html#adding-tags-to-a-page-model
    """

    content_object = ParentalKey(
        "BlogDetailPage",
        related_name="tagged_items",
        on_delete=models.CASCADE,
    )


class Author(models.Model):
    name = models.CharField(max_length=250)
    bio = models.TextField()
    panels = [
        FieldPanel("name"),
        FieldPanel("bio"),
    ]

    def __str__(self):
        return self.name


class BlogDetailPage(Page):
    """
    1. https://docs.wagtail.org/en/stable/advanced_topics/tags.html#adding-tags-to-a-page-model
        - To add tagging to a page model, you’ll need to define a ‘through’ model inheriting from TaggedItemBase to set up the many-to-many relationship between django-taggit’s Tag model and your page model, and add a ClusterTaggableManager accessor to your page model to present this relation as a single tag field.

    2. https://docs.wagtail.org/en/latest/reference/streamfield/blocks.html#wagtail.blocks.StreamBlock
        - A block consisting of a sequence of sub-blocks of different types, which can be mixed and reordered at will. Used as the overall mechanism of the StreamField itself, but can also be nested or used within other structural block types.

    3. https://docs.wagtail.org/en/latest/reference/streamfield/blocks.html#wagtail.blocks.StructBlock
        - A block consisting of a fixed group of sub-blocks to be displayed together.

    """
    password_required_template = "blogpages/password_required.html"
    parent_page_types = ["blogpages.BlogIndexPage"]
    subpage_types = []
    subtitle = models.CharField(
        max_length=250,
    )
    # body = RichTextField(
    #     blank=True,
    #     features=["bold", "italic", "link", "image"],
    # )
    body = StreamField(
        [
            (
                "info",
                blocks.StaticBlock(
                    admin_text="This is content divider with extra info"
                )
            ),
            ("faq", blocks.ListBlock(
                blocks.StructBlock(
                    [
                        ("question", blocks.TextBlock()),
                        ("answer", blocks.RichTextBlock(
                            features=["bold", "italic", "link", ]
                            )
                         ),
                    ]       
                ),
                min_num=1,
                max_num=10,
                )),
            ("text", blocks.TextBlock()),
            ("image", ImageChooserBlock()),
            (
                "caraousel",
                blocks.StreamBlock(
                    [
                        ("image", ImageChooserBlock()),
                        (
                            "quotation",
                            blocks.StructBlock(
                                [
                                    ("text", blocks.TextBlock()),
                                    ("author", blocks.TextBlock()),
                                ]
                            ),
                        ),
                    ],
                ),
            ),
            ("doc", DocumentChooserBlock()),
            (
                "page",
                blocks.PageChooserBlock(
                    required=False,
                    page_type="home.HomePage",
                ),
            ),
            ("author", SnippetChooserBlock("blogpages.Author")),
            (
                "call_to_action_1",
                blocks.StructBlock(
                    [
                        (
                            "text",
                            blocks.RichTextBlock(
                                required=True,
                                features=["bold", "italic", "link", "image"],
                            ),
                        ),
                        (
                            "page",
                            blocks.PageChooserBlock(required=False),
                        ),
                        (
                            "button_text",
                            blocks.CharBlock(max_length=100),
                        ),
                    ]
                ),
            ),
        ],
        use_json_field=True,
        blank=True,
        null=True,
        block_counts={
            "text": {"min_num": 1, "max_num": 20},
            "image": {"min_num": 1, "max_num": 20},
        },
    )
    tags = ClusterTaggableManager(
        through=BlogPageTags,
        blank=True,
    )

    content_panels = Page.content_panels + [
        FieldPanel("subtitle"),
        FieldPanel("body"),
        FieldPanel("tags"),
    ]

    def clean(self):
        super().clean()
        errors = {}

        if "blog" in self.title.lower():
            errors["title"] = "Cannot use word blog"
        if "blog" in self.subtitle.lower():
            errors["subtitle"] = "Cannot use word blog"

        if "blog" in self.slug.lower():
            errors["slug"] = "Cannot use word blog"

        if errors:
            raise ValidationError(errors)

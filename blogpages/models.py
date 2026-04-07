from django.db import models
from wagtail.models import (
    Page,
    DraftStateMixin,
    RevisionMixin,
    LockableMixin,
    PreviewableMixin,
)
from wagtail.admin.panels import FieldPanel, PublishingPanel, MultiFieldPanel
from wagtail.fields import RichTextField, StreamField
from django.core.exceptions import ValidationError
from modelcluster.fields import ParentalKey
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase
from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock
from wagtail.documents.blocks import DocumentChooserBlock
from wagtail.snippets.blocks import SnippetChooserBlock
from custom_blocks import blocks as custom_blocks
from django.contrib.contenttypes.fields import GenericRelation
from wagtail.search import index
from wagtail.contrib.routable_page.models import RoutablePageMixin, path, re_path
from django.http import JsonResponse
from wagtail.api import APIField
from rest_framework.fields import Field
from wagtail.images import get_image_model
from wagtail.templatetags.wagtailcore_tags import richtext

from wagtail.models import TranslatableMixin, BootstrapTranslatableMixin

# ! IMP Note
# If models is new (noo migrations) =>
# Use TranslatableMixin in model and it meta directly 
# if existing then 1st bootsrap => 
# change migrations files (Only makemigrations)
# once done change Bootstrap to Translatable => migrate 

# Create your models here.


class BlogIndexPage(RoutablePageMixin, Page):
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
    
    # @path("")
    # def default_blog_page(self,request):
    #     course_name = "The Ultimate Wagtail Devlopers Course"
    #     return self.render(
    #         request,
    #         context_overrides={
    #             "course_name": course_name,
    #         },  
    #     )
    
    def get_sitemap_urls(self, request=None):
        sitemap = super().get_sitemap_urls(request)
        last_mod = BlogDetailPage.objects.live().order_by("-last_published_at").first()
        sitemap.append(
            {
                "location": self.get_full_url(request) + self.reverse_subpage("all_blog_posts"),
                "lastmod": (self.last_published_at or self.latest_revision_created_at),
                # "lastmod":(last_mod.last_published_at or last_mod.latest_revision_created_at),
            }
        )
        sitemap.append(
            {
                "location": self.get_full_url(request)
                + self.reverse_subpage("blog_tag", args=["wagtail"]),
            }
        )
        sitemap.append(
            {
                "location": self.get_full_url(request)
                + self.reverse_subpage("blog_tags", args=[2026]),
            }
        )
        return sitemap 

    
    @path("all", name="all_blog_posts")
    def all_blog_posts(self, request):
        posts = BlogDetailPage.objects.live().public()
        return self.render(
            request,
            context_overrides={
                "posts": posts,
            },
            template="blogpages/blog_index_page.html",
        )

    @path("tags/<str:tag>/", name="blog_tag")
    @path("tags/<str:tag>/", name="blog_tags")
    def blog_posts_by_tag(self, request, tag=None):
        posts = BlogDetailPage.objects.live().public().filter(tags__name=tag)
        # if not tag:
        #     return self.get(request)
            
        return self.render(
            request,
            context_overrides={
                "posts": posts,
                "tag": tag,
            },
            template="blogpages/blog_posts_by_tag.html",
        )

    @re_path(r"^api/(\d+)/$", name="api_blog")
    def api_response(self, request, year):
        posts = BlogDetailPage.objects.live().public().filter(first_published_at__year=year)
        return JsonResponse(
            {
                "year":year,
                "posts":list(posts.values("title","first_published_at"))
            }
        )
        
    
    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request)
        # DEPRECATED --> BlogDetailPage.objects.live.public()
        context["blogpages"] = BlogDetailPage.objects.live().public()[:5]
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


class AuthorSerializer(Field):
    def to_representation(self, value):
        return {
            "name": value.name,
            "bio": value.bio,
        }


class Author(
    TranslatableMixin,
    PreviewableMixin,
    LockableMixin,
    DraftStateMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    name = models.CharField(max_length=250)
    bio = models.TextField()
    revisions = GenericRelation(
        "wagtailcore.Revision",
        related_query_name="author",
    )
    panels = [
        FieldPanel("name", permission="blogpages.can_edit_author_name"),
        FieldPanel("bio"),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("name"),
        index.FilterField("name"),
        index.AutocompleteField("name"),
        index.SearchField("bio"),
    ]

    def __str__(self):
        return self.name

    @property
    def preview_modes(self):
        return PreviewableMixin.DEFAULT_PREVIEW_MODES + [("dark_mode", "Dark Mode")]

    def get_preview_template(self, request, mode_name):
        templates = {
            "": "includes/author.html",
            "dark_mode": "includes/author_dark.html",
        }
        return templates.get(mode_name, templates[""])

    def get_preview_context(self, request, mode_name):
        context = super().get_preview_context(request, mode_name)
        if mode_name == "dark_mode":
            context["warning"] = "This is a dark mode preview"
        return context
    
    class Meta(
        TranslatableMixin.Meta):
        permissions = [
            ("can_edit_author_name", "Can Edit Author Name"),
        ]


class ImageSerializer(Field):
    def to_representation(self, value):
        return {
            "orginal": {
                "url": value.file.url,
                "width": value.width,
                "height": value.height,
            },
            "thumbnail": {
                "url": value.get_rendition("max-100x100").url,
                "width": value.get_rendition("max-100x100").width,
                "height": value.get_rendition("max-100x100").height,
            },
        }


class RichTextFieldSerializer(Field):
    def to_representation(self, value):
        return richtext(value)


class BlogDetailPage(Page):
    """
    1. https://docs.wagtail.org/en/stable/advanced_topics/tags.html#adding-tags-to-a-page-model
        - To add tagging to a page model, you’ll need to define a ‘through’ model inheriting from TaggedItemBase to set up the many-to-many relationship between django-taggit’s Tag model and your page model, and add a ClusterTaggableManager accessor to your page model to present this relation as a single tag field.

    2. https://docs.wagtail.org/en/latest/reference/streamfield/blocks.html#wagtail.blocks.StreamBlock
        - A block consisting of a sequence of sub-blocks of different types, which can be mixed and reordered at will. Used as the overall mechanism of the StreamField itself, but can also be nested or used within other structural block types.

    3. https://docs.wagtail.org/en/latest/reference/streamfield/blocks.html#wagtail.blocks.StructBlock
        - A block consisting of a fixed group of sub-blocks to be displayed together.

    """

    parent_page_types = ["blogpages.BlogIndexPage"]
    subpage_types = []
    intro = RichTextField(blank=True)
    subtitle = models.CharField(
        max_length=250,
    )
    image_bg = models.ForeignKey(
        get_image_model(),
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    body = StreamField(
        [
            (
                "info",
                custom_blocks.InfoBlock(),
            ),
            ("faq", custom_blocks.FAQListBlock()),
            ("text", custom_blocks.TextBlock()),
            ("image", custom_blocks.ImageBlock()),
            ("caraousel", custom_blocks.CarouselBlock()),
            ("doc", DocumentChooserBlock(group="Standalone Block")),
            ("page", custom_blocks.PageBlock()),
            # ("author", SnippetChooserBlock("blogpages.Author")),
            ("call_to_action_1", custom_blocks.CallToActionBlock()),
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
    author = models.ForeignKey(
        "blogpages.Author",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )

    @property
    def custom_content(self):
        return "Tthis is custom content"

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("author"),
                FieldPanel("tags"),
            ],
            heading="Author and Tags",
            # permission="home.add_author", # Only Admins can see
        ),
        FieldPanel("intro"),
        FieldPanel("subtitle"),
        FieldPanel("image_bg"),
        FieldPanel("body"),
    ]

    api_fields = [
        APIField("intro", serializer=RichTextFieldSerializer()),
        APIField("subtitle"),
        APIField("author", serializer=AuthorSerializer()),
        APIField("image_bg", serializer=ImageSerializer()),
        APIField("body"),
        APIField("custom_content"),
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

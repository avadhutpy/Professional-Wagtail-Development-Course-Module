from wagtail import blocks
from wagtail.images.blocks import ImageChooserBlock
from wagtail.documents.blocks import DocumentChooserBlock
from wagtail.snippets.blocks import SnippetChooserBlock
from django.core.exceptions import ValidationError
from wagtail.blocks import StructBlockValidationError, ListBlockValidationError

# Customise TextBlock
class TextBlock(blocks.TextBlock):
    def __init__(self, **kwargs):
        super().__init__(
            **kwargs,
            help_text="This is Custom TextBlock",
            required=False,
        )
    def clean(self, value):
        value = super().clean(value)
        if "wordpress" in value.lower():
            raise ValidationError("Cannot use word wordpress")
        return value

    class Meta:
        label = "Text"
        template = "custom_blocks/text_block.html"
        group = "Standalone Block"



class InfoBlock(blocks.StaticBlock):
    class Meta:
        # icon = "info"
        template = "custom_blocks/info_block.html"
        admin_text = "This is content divider with extra info"
        label = "Info"


class FAQBlock(blocks.StructBlock):
    question = blocks.CharBlock(max_length=150)
    answer = blocks.RichTextBlock(features=["bold", "italic", "link"])

    class Meta:
        # icon = "info"
        # template = "blocks/info.html"
        admin_text = "This is FAQ"
        label = "FAQ StructBlock"
    
    def clean(self, value):
        cleaned_data = super().clean(value)
        if "wordpress" in str(cleaned_data["answer"]).lower():
            raise StructBlockValidationError({"question":ValidationError("Cannot use word wordpress")})
        return cleaned_data



class FAQListBlock(blocks.ListBlock):
    def __init__(self, **kwargs):
        super().__init__(FAQBlock(), **kwargs)
        
    def clean(self, value):
        cleaned_data = super().clean(value)
        errors = {}
        for index, obj in enumerate(cleaned_data):
            if "wordpress" in str(obj["answer"]).lower():
                errors[index] = ValidationError("Cannot use word wordpress")
        if errors:
            raise ListBlockValidationError(errors)
        
        return cleaned_data


    class Meta:
        min_num = 1
        max_num = 10
        label = "FAQ"
        template = "custom_blocks/faq_list_block.html"

class CarouselBlock(blocks.StreamBlock):
    image = ImageChooserBlock()
    quotation = blocks.StructBlock(
        [
            ("text", blocks.TextBlock()),
            ("author", blocks.TextBlock()),
        ]
    )
    
    def clean(self, value):
        value = super().clean(value)
        images = [item for item in value if item.block_type == "image"]
        quotations = [item for item in value if item.block_type == "quotation"]
        if not images or not quotations:
            raise ValidationError("You must have at least one image and one quotation")
        
        if len(images) != len(quotations):
            raise ValidationError("You must have the same number of images and quotations")
        return value


    class Meta:
        # icon = "image"
        template = "custom_blocks/carousel_block.html"
        label = "Carousel"


class CallToActionBlock(blocks.StructBlock):
    text = blocks.RichTextBlock(
        required=True,
        features=["bold", "italic", "link"],
    )
    page = blocks.PageChooserBlock(required=False)
    button_text = blocks.CharBlock(max_length=100, required=False)

    class Meta:
        label = "Call to Action"
        template = "custom_blocks/call_to_action_block.html"
    
    def get_context(self, value, parent_context=None):
        context= super().get_context(value, parent_context)
        context["course_name"] = "Wagtail Course"
        page = value.get("page")
        button_text = value.get("button_text")
        context["button_copy"] = button_text if button_text else f"Learn more about {page.title}"
        return context

        
class ImageBlock(ImageChooserBlock):
    
    def get_api_representation(self, value, context=None):
        return {
            "id": value.id,
            "title": value.title,
            "src": value.get_rendition("max-100x100").url,
        }
    
    class Meta:
        label = "Image"
        template = "custom_blocks/image_block.html"
    
    # ! Bad Example/ For explanation only
    # def get_context(self, value, parent_context=None):
    #     context = super().get_context(value, parent_context)
    #     context["blog_posts"] = BlogDetail.objects.all().live().public()
    #     return context

        

class PageBlock(blocks.PageChooserBlock):
    def __init__(self, **kwargs):
        super().__init__(
            **kwargs,
            help_text="This is Custom TextBlock",
            required=False,
            page_type="home.HomePage",
        )
        
    def get_api_representation(self, value, context=None):
        return{
            "id": value.id,
            "title": value.title,
            "subtitle": value.specific.subtitle,

            "slug": value.slug,
            "url": value.url,
        }
        
    class Meta:
        label = "Page"
        template = "custom_blocks/page_block.html"


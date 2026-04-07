from wagtail.images.formats import Format, register_image_format

# ! This is for RichTextField(feature["image"])
# In richtext block /image, once image uploaded > thumbnail option 

#  https://docs.wagtail.org/en/stable/advanced_topics/images/changing_rich_text_representation.html
# https://docs.wagtail.org/en/stable/advanced_topics/customization/page_editing_interface.html#image-formats-in-the-rich-text-editor

register_image_format(
    Format(name="thumbnail", label="150x150 thumbnail", classname="richtext-image thumbnail-150", filter_spec="fill-150x150")
)
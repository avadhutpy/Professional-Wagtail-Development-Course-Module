# https://docs.wagtail.org/en/stable/reference/hooks.html

from wagtail.admin.panels import FieldPanel
from wagtail.snippets.models import register_snippet
from wagtail.snippets.views.snippets import SnippetViewSet
from taggit.models import Tag
from blogpages.models import Author
from django.core.cache import cache
from wagtail.coreutils import make_wagtail_template_fragment_key
from wagtail import hooks
# from django.contrib.sites.shortcuts import get_current_site
from wagtail.models import Site
from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied
from wagtail.admin.ui.components import Component
from django.utils.safestring import mark_safe
from wagtail.admin.site_summary import SummaryItem
from wagtail.models import Page


@register_snippet
class TagSnippetViewSet(SnippetViewSet):
    """
    name and slug fields come from -> class Tag(TagBase) -> class TagBase(NaturalKeyModel) in taggit
    """
    
    model = Tag
    icon= "tag"
    add_to_admin_menu = True
    menu_label = "Tags"
    menu_order = 200
    list_display = ("name","slug") 
    search_fields = ("name",)
    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
    ]
    
@register_snippet
class AuthorSnippetViewSet(SnippetViewSet):
    model = Author
    add_to_admin_menu=False
    panels = [
        FieldPanel("name"),
        FieldPanel("bio"),
    ]
    
    
# https://docs.wagtail.org/en/stable/reference/hooks.html#after-publish-page



@hooks.register("after_publish_page")
def delete_all_cache(request,page):
    # site = get_current_site(request)
    site = Site.find_for_request(request)
    key = make_wagtail_template_fragment_key("streamfields", page,site)
    cache.delete(key)
    
# FIXME: Broken Permission Logic
@hooks.register("register_permissions")
def can_edit_author_name():
    """
    Is not Working 
    """
    
    return Permission.objects.filter(content_type__app_label="blogpages",codename="can_edit_author_name",)

class WelcomePanel(Component):
    order = 50
    template_name = "panels/welcome_panel.html"

    def get_context_data(self, parent_context):
        context = super().get_context_data(parent_context)
        context["request"] = parent_context["request"]
        context["username"] = parent_context["request"].user.username
        
        return context
    
    
    class Media:
        css = {
            "all": ("css/welcome_panel.css",)
        }
        js = ("js/welcome_panel.js",)

    
    # ? One of the ways
    # def render_html(self, parent_context):
    #     return mark_safe(
    #         """
    #         <section class="panel summary">
    #             <div class="help-block help-info">
    #                 <h1>Welcome to the Blog Admin</h1>
    #                 <p>Manage your authors, tags, and blog posts from here.</p>
    #             </div>
    #         </section>
    #         """
    #     )


@hooks.register("construct_homepage_panels")
def add_welcome_panel(request, panels):
    panels.append(WelcomePanel())


class NewSummaryItem(SummaryItem):
    order = 200
    template_name = "panels/summary_item.html"
    def get_context_data(self, parent_context):
        context = super().get_context_data(parent_context)
        context["purchases"] = 1000
        return context
    
    


class UnpublishedPages(SummaryItem):
    order = 300
    template_name = "panels/unpublished_pages.html"
    
    def get_context_data(self, parent_context):
        context = super().get_context_data(parent_context)
        context["total"] = Page.objects.filter(live=False).count()
        return context
    

@hooks.register("construct_homepage_summary_items")
def add_new_summary_item(request, items):
    items.append(NewSummaryItem(request))  # request comes from SummaryItem
    items.append(UnpublishedPages(request))
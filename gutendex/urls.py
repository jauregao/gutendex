from django.urls import include, re_path
from django.views.generic import TemplateView

from rest_framework import routers

from books import views


router = routers.DefaultRouter()
router.register(r'books', views.BookViewSet)

urlpatterns = [
    re_path(r'^$', TemplateView.as_view(template_name='home.html')),
    re_path(r'^books/(?P<gutenberg_id>\d+)/html/$', views.book_html, name='book-html'),
    re_path(r'^', include(router.urls)),
]

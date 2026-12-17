from django.urls import path
from . import views

app_name = "schools"

urlpatterns = [
    path("", views.school_list, name="school_list"),
    path("school/<slug:slug>/", views.school_detail, name="school_detail"),
    path("list-your-school/", views.list_your_school, name="list_your_school"),
]
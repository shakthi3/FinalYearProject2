from django.urls import path
from .views import home,index, profile, RegisterView,logout_view
from . import views

urlpatterns = [
    path('', home, name='users-home'),
    path('register/', RegisterView.as_view(), name='users-register'),
    path('profile/', profile, name='users-profile'),
    path('logout_view/',logout_view,name='logout_view'),
    path('index/', index, name='users-index'),
    path('chatbot/', views.chatbot_response_view,name='chatbot'),


    path("entertainment/", views.entertainment_finder, name="entertainment"),
    path("search_places/", views.search_places, name="search_places"),
    path("parse_query/", views.parse_query, name="parse_query"),
    path("gemini_desc/", views.gemini_desc, name="gemini_desc"),

    ]
 
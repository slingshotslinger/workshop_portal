from django.urls import path

from . import views

app_name = 'workshops'

urlpatterns = [
    path('', views.workshop_list, name='workshop_list'),
    path('workshops/create/', views.workshop_create, name='workshop_create'),
    path('workshops/<int:pk>/', views.workshop_detail, name='workshop_detail'),
    path('workshops/<int:pk>/edit/', views.workshop_update, name='workshop_update'),
    path('workshops/<int:pk>/delete/', views.workshop_delete, name='workshop_delete'),
    path('proposals/', views.proposal_list, name='proposal_list'),
    path('proposals/submit/', views.proposal_create, name='proposal_create'),
]

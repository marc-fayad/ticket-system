"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from tickets.views import create_ticket, my_tickets, ticket_detail, update_ticket, staff_queue

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", my_tickets, name="my_tickets"),
    path("accounts/login/", LoginView.as_view(), name="login"),
    path("tickets/new/", create_ticket, name="create_ticket"),
    path("tickets/<int:pk>/", ticket_detail, name="ticket_detail"),
    path("tickets/<int:pk>/edit/", update_ticket, name="update_ticket"),
    path("staff/queue/", staff_queue, name="staff_queue"),
    path("accounts/logout/", LogoutView.as_view(), name="logout"),
]

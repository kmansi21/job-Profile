"""
URL configuration for jobprofile project.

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
from . import views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('jobs/',views.homepage),
    path('register/',views.register),
    path('adduser/',views.adduser),
    path('login/',views.login),
    path('seekerDashboard/',views.seeker),
    path('newprofile/',views.newprofile),
    path('addprofile/',views.addprofile),
    path('modifyprofile/',views.modifyprofile),
    path('updateprofile/',views.updateprofile),
    path('displayprofile/',views.myprofile),
    path('deleteprofile/',views.deleteprofile),
    path('removeprofile/',views.removeprofile),
    path('forgot-password/',views.forgotpassword),
    
    path('recruiterDashboard/',views.recruiter),
    path('search-profile/',views.searchprofile),
    path('follow-up/',views.followup_page),
    path('addfollowup/', views.add_followup),
    path('shortlisted/',views.shortlisted),
    path('Rejected/',views.Rejected),
    path("arrange-interview/", views.arrange_interview),
    path("save-interview/", views.save_interview),

path("reports/", views.interview_report),
    
    
    
    
    
    path('logout/',views.logout),
]

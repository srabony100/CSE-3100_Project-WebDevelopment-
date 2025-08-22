from django.urls import path
from django.contrib import admin

from . import views


urlpatterns=[
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('courses/', views.courses, name='courses'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('courses/python/',views.python,name='python'),
    path('courses/python/basic_topics_python/', views.basic_topics_python, name='basic_topics_python'),
    path('courses/python/data_structure_python/', views.data_structure_python, name='data_structure_python'),
    path('courses/python/functions_python/', views.functions_python, name='functions_python'),
    path('courses/python/modules_packages_python/', views.modules_packages_python, name='modules_packages_python'),
    path('courses/python/file_handling_python/', views.file_handling_python, name='file_handling_python'),
    path('courses/python/oop_python/', views.oop_python, name='oop_python'),
    path('courses/python/advanced_topics_python/', views.advanced_topics_python, name='advanced_topics_python'),
    path('courses/python/quiz_python/', views.quiz_python, name='quiz_python'),
    path('courses/python/quiz_python/quiz_score/', views.quiz_score, name='quiz_score'),


]
from django.urls import path
from core import views

app_name = "core"


urlpatterns = [
    path('', views.IndexTemplateView.as_view(), name='index'),
    path('about/', views.AboutTemplateView.as_view(), name='about'),
    path('courses/', views.CoursesTemplateView.as_view(), name='courses'),
    path('team/', views.TeamTemplateView.as_view(), name="team"),
    path('testimonial/', views.TestimonialTemplateView.as_view(), name='testimonial'),
    path('contact/', views.ContactTemplateView.as_view(), name='contact'),
    path('courses/<int:category_id>/', views.CoursesListView.as_view(), name='course-list'),
    path('quiz/', views.CourseQuizTemplateView.as_view(), name="course-quiz"),
    path('generate-mcq/', views.GenerateMCQView.as_view(), name='generate_mcq'),
]
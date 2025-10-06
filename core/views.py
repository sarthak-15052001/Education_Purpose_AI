from django.shortcuts import render
from django.views.generic import TemplateView, CreateView, ListView, View
from core.gpt import recommend_courses, parse_recommendations
from core.models import *
from core.forms import ContactForm
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Count
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import os
import json
import traceback
from core.mcq import generate_mcqs



# Create your views here.

class IndexTemplateView(TemplateView):
  template_name = 'core/index.html'   

  def get_context_data(self, **kwargs):
      context = super().get_context_data(**kwargs)
      categories = CoursesCategory.objects.all()

      # annotate each category with number of courses
      for cat in categories:
          cat.course_count = cat.course_category.count()
        
      context['categories'] = categories
      return context

class AboutTemplateView(TemplateView):
  template_name = 'core/about.html'


class CoursesTemplateView(TemplateView):
    template_name = 'core/courses.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        categories = CoursesCategory.objects.annotate(course_count=Count('course_category'))
        context["categories"] = categories
        return context

    def post(self, request, *args, **kwargs):
        user_query = request.POST.get("user_query")
        recommendations = ""
        recommendations_list = []

        if user_query:
            recommendations = recommend_courses(user_query)
            recommendations_list = parse_recommendations(recommendations)

        # Get categories for the template
        categories = CoursesCategory.objects.annotate(course_count=Count('course_category'))

        return render(request, self.template_name, {
            "recommendations": recommendations,
            "recommendations_list": recommendations_list,
            "user_query": user_query,
            "categories": categories
        })

class TeamTemplateView(TemplateView):
  template_name = 'core/team.html'

class TestimonialTemplateView(TemplateView):
  template_name = 'core/testimonial.html'

class ContactTemplateView(CreateView):
  model = Contact
  template_name = 'core/contact.html'
  form_class = ContactForm
  success_url = reverse_lazy('core:contact')


  def form_valid(self, form):
     messages.success(self.request, "Message has been sent succeessfully!")
     return super().form_valid(form)
  

class CoursesListView(ListView):
    model = Courses
    template_name = 'core/course-list.html'
    context_object_name = 'courses'

    def get_queryset(self):
        category_id = self.kwargs.get("category_id")
        return Courses.objects.filter(category_id=category_id)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        category_id = self.kwargs.get("category_id")
        context["category"] = get_object_or_404(CoursesCategory, id=category_id)
        return context
    


class CourseQuizTemplateView(TemplateView):
   template_name = 'core/quiz.html'



@method_decorator(csrf_exempt, name='dispatch')
class GenerateMCQView(View):
    def post(self, request):
        try:
            file = request.FILES.get("file")
            num_mcqs = int(request.POST.get("num_mcqs", 3))
            subject = request.POST.get("subject")
            complexity = request.POST.get("complexity", "Simple")

            if not file or not subject:
                return JsonResponse({"error": "Please upload a file and enter a subject."}, status=400)

            text = file.read().decode("utf-8", errors="ignore")

            # ✅ Use function from mcq.py
            response = generate_mcqs(text, num_mcqs, subject, complexity)

            quiz_output = response.get("quiz")
            review_output = response.get("review")

            try:
                quiz_data = json.loads(quiz_output)
            except Exception:
                quiz_data = {"error": "Failed to parse quiz JSON output.", "raw_output": quiz_output}

            return JsonResponse({"quiz": quiz_data, "review": review_output})

        except Exception as e:
            traceback.print_exc()
            return JsonResponse({"error": str(e)}, status=500)
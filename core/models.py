from django.db import models

# Create your models here.


class CoursesCategory(models.Model):
    category = models.CharField(max_length=100, blank=True)
    category_image = models.ImageField(upload_to="category/images/", blank=True, null=True)

    def __str__(self):
        return self.category

class Courses(models.Model):
    category = models.ForeignKey(CoursesCategory, on_delete=models.CASCADE, related_name='course_category')
    course_title = models.CharField(max_length=100)
    instructor = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    course_image = models.ImageField(upload_to="courses/images/", blank=True, null=True)

    def __str__(self):
        return self.course_title


class Contact(models.Model): 
    name = models.CharField(max_length=100)
    email = models.CharField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"
from django.contrib import admin
from core.models import *
from django.utils.safestring import mark_safe


# Register your models here.
@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'email', 'subject', 'message', 'created_at']


@admin.register(CoursesCategory)
class CoursesCategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'category', 'display_course_category_image']

    def display_course_category_image(self, obj):
        if obj.category_image:
            return mark_safe('<img src="{}" width="50px" height="50px" />'.format(obj.category_image.url))
        return None    
    display_course_category_image.short_description = 'Course Catgeory image'


@admin.register(Courses)
class CoursesAdmin(admin.ModelAdmin):
    list_display = ['id', 'category', 'course_title', 'instructor', 'price', 'display_course_image']

    def display_course_image(self, obj):
        if obj.course_image:
            return mark_safe('<img src="{}" width="50px" height="50px" />'.format(obj.course_image.url))
        return None    
    display_course_image.short_description = 'Course image'
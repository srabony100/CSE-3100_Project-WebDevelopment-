from django.contrib import admin
from .models import PythonQuestion, QuizAttempt

@admin.register(PythonQuestion)
class PythonQuestionAdmin(admin.ModelAdmin):
    list_display = ("question_text", "correct_option", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("question_text", "option1", "option2", "option3", "option4")

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "score", "total", "submitted_at")
    list_filter = ("submitted_at",)
    search_fields = ("user__username",)

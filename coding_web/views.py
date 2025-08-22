from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.db.models.functions import Random
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required

from .models import PythonQuestion, QuizAttempt


def index(request):
    return render(request,'index.html')

def about(request):
    return render(request,'about.html')

def courses(request):
    return render(request,'courses.html')


# ----- Signup: email + username + password; auto-login after successful signup -----
def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username'].strip()
        email = request.POST['email'].strip().lower()
        password = request.POST['password']
        password2 = request.POST['password2']

        if password != password2:
            messages.error(request, "Passwords do not match!")
            return redirect('signup')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken!")
            return redirect('signup')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already in use!")
            return redirect('signup')

        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()

        # welcome email
        try:
            send_mail(
                'Welcome to CodeBeginner!',
                f'Hi {username}, your account was created successfully.',
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=True,
            )
        except Exception:
            pass

        # Auto-login right after signup
        auth_login(request, user)
        messages.success(request, f"Welcome, {username}!")
        next_url = request.GET.get('next') or request.POST.get('next') or 'index'
        return redirect(next_url)

    return render(request, 'signup.html')


# ----- Login: username + password -----
def login_view(request):
    if request.method == 'POST':
        username = request.POST['username'].strip()
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            next_url = request.GET.get('next') or request.POST.get('next') or 'index'
            return redirect(next_url)
        else:
            messages.error(request, "Invalid credentials!")
            return redirect('login')
    return render(request, 'login.html')


def logout_view(request):
    auth_logout(request)
    return redirect('login')


# ----- Python course pages -----
def python(request):
    return render(request,'python.html')

def basic_topics_python(request):
    return render(request,'basic_topics_python.html')

def data_structure_python(request):
    return render(request,'data_structure_python.html')

def functions_python(request):
    return render(request,'functions_python.html')

def modules_packages_python(request):
    return render(request,'modules_packages_python.html')

def file_handling_python(request):
    return render(request,'file_handling_python.html')

def oop_python(request):
    return render(request,'oop_python.html')

def advanced_topics_python(request):
    return render(request,'advanced_topics_python.html')


# ----- QUIZ -----
@require_http_methods(["GET", "POST"])
def quiz_python(request):
    """
    GET: show up to 20 random active questions (no login needed).
         Save their IDs in session to keep the same set when submitting.
    POST: if not logged in -> message + redirect to login with ?next=...
          if logged in -> grade, store attempt, show result.
    """
    SESSION_KEY = "python_quiz_qids"

    if request.method == "GET":
        qs = list(
            PythonQuestion.objects.filter(is_active=True)
            .order_by(Random())[:20]
            .values("id", "question_text", "option1", "option2", "option3", "option4")
        )
        qids = [q["id"] for q in qs]
        request.session[SESSION_KEY] = qids
        return render(request, 'quiz_python.html', {"questions": qs})

   
    if not request.user.is_authenticated:
        messages.warning(request, "Please sign in to submit your quiz.")
        return redirect(f"{settings.LOGIN_URL}?next={request.path}")

    qids = request.session.get(SESSION_KEY, [])
    if not qids:
        messages.info(request, "Your quiz session expired. Please retake the quiz.")
        return redirect('quiz_python')

    
    ordered = list(PythonQuestion.objects.filter(id__in=qids, is_active=True))
    by_id = {q.id: q for q in ordered}
    ordered = [by_id[qid] for qid in qids if qid in by_id]

    total = len(ordered)
    score = 0
    details = []

    for q in ordered:
        field = f"q_{q.id}"
        user_ans = request.POST.get(field)      
        is_correct = (str(q.correct_option) == str(user_ans)) if user_ans else False
        if is_correct:
            score += 1
        details.append({
            "id": q.id,
            "question_text": q.question_text,
            "options": [q.option1, q.option2, q.option3, q.option4],
            "correct_option": q.correct_option,
            "user_answer": int(user_ans) if user_ans else None,
            "is_correct": is_correct,
        })

    QuizAttempt.objects.create(user=request.user, score=score, total=total)

    request.session.pop(SESSION_KEY, None)

    return render(request, 'quiz_score.html', {
        "score": score,
        "total": total,
        "details": details,
    })


@login_required(login_url='login')
def quiz_score(request):
    if request.method == "POST":
        answers = request.POST
        score = 0
        for key, user_answer in answers.items():
            if key.startswith('q_'):  
                qid = int(key.split('_')[1])
                from .models import PythonQuiz
                question = PythonQuiz.objects.get(id=qid)
                if user_answer == question.correct_answer:
                    score += 1
        
        return render(request, 'quiz_score.html', {'score': score})
    
    return render(request, 'quiz.html', {'message': 'You must complete the quiz first.'})
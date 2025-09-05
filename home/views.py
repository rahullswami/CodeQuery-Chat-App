from django.shortcuts import render, redirect, get_object_or_404
from .models import Space, Question, Answer, Notification, Follow
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import *
from django.db.models import Q
from django.http import JsonResponse


@login_required(login_url='/accounts/login/')
def home(request):
    questions = Question.objects.all().order_by('-created_at')
    spaces = Space.objects.all().order_by('-created_at')
    user_notifications = Notification.objects.filter(user=request.user).order_by('-created_at')

    if request.GET.get('search'):
        search = request.GET.get('search')

        questions = Question.objects.filter(
            Q(title__icontains=search) | 
            Q(content__icontains=search) |
            Q(created_at__icontains=search)
        )

  
        

    if request.method == 'POST':
        if 'question' in request.POST:
            ques = request.POST.get('question')
            image = request.FILES.get('image')
            message = request.POST.get('message')

            question = Question.objects.create(
                user=request.user,
                title=ques,
                content=message,
                image=image,
            )
            question.save()

            # Create notifications for all users except the one who posted the question
            users = User.objects.exclude(id=request.user.id)
            notification_message = f"{request.user.username} posted a new question: {ques}"
            notifications = [Notification(user=user, sender=request.user, notification_type='question_posted', message=notification_message) for user in users]
            Notification.objects.bulk_create(notifications)

            return redirect('home')

        elif 'answer' in request.POST:
            question_id = request.POST.get('question_id')
            question = get_object_or_404(Question, id=question_id)
            form = AnswerForm(request.POST)
            if form.is_valid():
                answer = form.save(commit=False)
                answer.user = request.user
                answer.question = question
                answer.save()

                # Create notification for the question owner
                if question.user != request.user:
                    notification_message = f"{request.user.username} answered your question: {question.title}"
                    Notification.objects.create(user=question.user, sender=request.user, notification_type='answer_posted', message=notification_message)

                return redirect('home')

    else:
        form = AnswerForm()

    return render(request, 'Quora.html', {'questions': questions, 'notifications': user_notifications, 'form': form, 'spaces': spaces,})




@login_required(login_url='/accounts/login/')
def answer(request, question_id):
    question = get_object_or_404(Question, id=question_id)
    if request.method == 'POST':
        form = AnswerForm(request.POST)
        if form.is_valid():
            answer = form.save(commit=False)
            answer.user = request.user
            answer.question = question
            answer.save()
            return redirect('answer', question_id=question.id)
    else:
        form = AnswerForm()

    answers = question.answers.all()
    return render(request, 'answer.html', {'question': question, 'form': form, 'answers': answers})



# following fucntions start 
@login_required(login_url='/accounts/login/')
def following(request):
    user = request.user
    followed_users = user.following.all()  # yeh Follow model ka queryset hai

    search = request.GET.get('search')
    if search:
        followed_users = followed_users.filter(
            Q(following__username__icontains=search) |
            Q(following__email__icontains=search) |
            Q(following__first_name__icontains=search) |
            Q(following__last_name__icontains=search)
        )

    # Suggested users (jo follow nahi kiye hain)
    suggested_users = User.objects.exclude(
        id__in=user.following.values_list('following_id', flat=True)
    ).exclude(id=user.id)

    return render(request, 'following.html', {
        'followed_users': followed_users,
        'suggested_users': suggested_users,
        'search': search
    })


@login_required(login_url='/accounts/login/')
def follow(request, user_id):
    user_to_follow = get_object_or_404(User, id=user_id)
    Follow.objects.get_or_create(follower=request.user, following=user_to_follow)
    return redirect('profile_view', username=user_to_follow.username)

@login_required(login_url='/accounts/login/')
def unfollow(request, user_id):
    user_to_unfollow = get_object_or_404(User, id=user_id)
    Follow.objects.filter(follower=request.user, following=user_to_unfollow).delete()
    return redirect('profile_view', username=user_to_unfollow.username)



@login_required(login_url='/accounts/login/')
def notification(request):
    user_notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'notifications.html', {'notifications': user_notifications})



# collage relete code admission too
@login_required(login_url='/accounts/login/')
def spaces(request):
    all_spaces = Space.objects.all()
    if request.GET.get('search'):
        search = request.GET.get('search')

        all_spaces = Space.objects.filter(
            Q(name__icontains=search) | 
            Q(description__icontains=search) |
            Q(created_at__icontains=search)
        )
    if request.method == 'POST':
        form = SpaceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('spaces')
    else:
        form = SpaceForm()
    
    return render(request, 'spaces.html', {'spaces': all_spaces, 'form': form })



@login_required(login_url='/accounts/login/')
def collage_view(request, id):
    collages = get_object_or_404(Space, id=id)
    return render(request, 'collage_view.html', {'collages':collages})

def admission(request):
    collage = Space.objects.all()
    if request.method == "POST":
        fullname = request.POST.get('fullname') 
        father = request.POST.get('parents')
        number = request.POST.get('mobile')
        email = request.POST.get('email')
        datetime = request.POST.get('datetime')
        destination = request.POST.get('destination')
        message = request.POST.get('message')

        user = CollageBooking.objects.filter(email=email, user=request.user)
        if user.exists():
            messages.info(request, 'Email is already use')
            return redirect('admission')

        user = CollageBooking.objects.create(
            user=request.user,
            fullname=fullname,
            parents=father,
            mobile=number,
            email=email,
            datetime=datetime,
            destination=destination,
            message=message,
        )
        
        user.save()
        messages.success(request, 'Your Hotel is Book successfullly')
        return redirect('spaces')
    
    return render(request, 'admission.html', {'collage': collage})




@login_required(login_url='/accounts/login/')
def profile(request):
    user = request.user
    user_questions = Question.objects.filter(user=user)
    user_answers = Answer.objects.filter(user=user)
    follower_count = Follow.objects.filter(following=user).count()

    context = {
        'profile_user': user,
        'user_questions': user_questions,
        'user_answers': user_answers,
        'follower_count': follower_count,
    }

    return render(request, 'profile.html', context)


@login_required(login_url='/accounts/login/')
def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)
    
    # Questions & Answers
    user_questions = Question.objects.filter(user=profile_user)
    user_answers = Answer.objects.filter(user=profile_user)
    
    # Followers count (Assuming Profile model has ManyToManyField to User named 'followers')
    follower_count = 0
    if hasattr(profile_user, 'profile'):
        follower_count = profile_user.profile.followers.count()

    # ✅ Correct follower count
    follower_count = Follow.objects.filter(following=profile_user).count()
        
    # 👇 Follow status check karo
    is_following = Follow.objects.filter(follower=request.user, following=profile_user).exists()


    return render(request, 'profile.html', {
        'profile_user': profile_user,
        'user_questions': user_questions,
        'user_answers': user_answers,
        'follower_count': follower_count,
        'is_following': is_following,
        'is_following': is_following,

    })

# send message view 
@login_required(login_url='/accounts/login/')
def send_message_view(request, username):
    receiver = get_object_or_404(User, username=username)
    all_messages = Message.objects.filter(
        sender__in=[request.user, receiver],
        receiver__in=[request.user, receiver]
    ).order_by('timestamp')

    form = MessageForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        message = form.save(commit=False)
        message.sender = request.user
        message.receiver = receiver
        message.save()
        return redirect('send_message', username=receiver.username)

    return render(request, 'inbox.html', {
        'receiver': receiver,
        'all_messages': all_messages,
        'form': form
    })



@login_required(login_url='/accounts/login/')
def check_new_messages(request, username):
    user = request.user
    receiver = get_object_or_404(User, username=username)
    latest = Message.objects.filter(sender=receiver, receiver=user).order_by('-timestamp').first()

    if latest:
        return JsonResponse({'message_id': latest.id})
    return JsonResponse({'message_id': 0})


@login_required(login_url='/accounts/login/')
def inbox_view(request):
    received_messages = Message.objects.filter(receiver=request.user).order_by('-timestamp')
    sent_messages = Message.objects.filter(sender=request.user).order_by('-timestamp')
    return render(request, 'inbox.html', {
        'received_messages': received_messages,
        'sent_messages': sent_messages
    })
 # delete functionality 

@login_required(login_url='/accounts/login/')
def delete_question(request, question_id):
    question = get_object_or_404(Question, id=question_id, user=request.user)
    question.delete()
    return redirect('home')

@login_required(login_url='/accounts/login/')
def delete_answer(request, answer_id):
    answer = get_object_or_404(Answer, id=answer_id, user=request.user)
    answer.delete()
    return redirect('home')

@login_required(login_url='/accounts/login/')
def delete_space(request, space_id):
    space = get_object_or_404(Space, id=space_id)
    space.delete()
    return redirect('spaces')




@login_required(login_url='/accounts/login/')
def like_question(request, question_id):
    question = get_object_or_404(Question, id=question_id)

    if request.user in question.likes.all():
        question.likes.remove(request.user)  # Unlike if already liked
    else:
        question.likes.add(request.user)  # Like if not already liked

    return redirect('home') 


@login_required(login_url='/accounts/login/')
def like_answer(request, answer_id):
    answer = get_object_or_404(Answer, id=answer_id)

    if request.user not in answer.likes.all():
        answer.likes.add(request.user)
    # Remove the else block so user can't unlike
    return redirect('home')  
from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='home'),
    path('following/', following, name='following'),
    path('answer/<int:question_id>/', answer, name='answer'),
    path('notification/', notification, name='notification'),

    # collage paths
    path('collage/', spaces, name='spaces'),
    path('collage/detail/<int:id>/', collage_view, name='collage_view'),
    path('admission/', admission, name='admission'),


    # profile paths
    path('profile/<str:username>/', profile_view, name='profile_view'),
    path('follow/<int:user_id>/', follow, name='follow'),
    path('unfollow/<int:user_id>/', unfollow, name='unfollow'),
    path('profile/', profile, name='profile'),

    # send message 
    path('message/<str:username>/', send_message_view, name='send_message'),
    path('inbox/', inbox_view, name='inbox'),
    path("chat/check/<str:username>/", check_new_messages, name="check_new_messages"),



    # foolowing paths ?
    path('following/', following, name='following'),
    path('follow/<int:user_id>/', follow, name='follow'),
    path('unfollow/<int:user_id>/', unfollow, name='unfollow'),

    # delete urls 
    path('delete_question/<int:question_id>/', delete_question, name='delete_question'),
    path('delete_answer/<int:answer_id>/', delete_answer, name='delete_answer'),
    path('delete_space/<int:space_id>/', delete_space, name='delete_space'),

    # like urls
    path('like/<int:question_id>/', like_question, name='like_question'),

    # Views for liking answers
    path('like-answer/<int:answer_id>/', like_answer, name='like_answer'),
    
]

# username = root
# password = root
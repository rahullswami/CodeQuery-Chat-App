from django.db import models
from django.contrib.auth.models import User

# Models


class Question(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='Question/posts', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name='liked_questions', blank=True)

    def total_likes(self):
        return self.likes.count()

    def __str__(self):
        return self.title

class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    likes = models.ManyToManyField(User, related_name='liked_answers', blank=True)

    def total_likes(self):
        return self.likes.count()

    def __str__(self):
        return f"Answer to {self.question.title} by {self.user.username}"


class Notification(models.Model):
    NOTIFICATION_TYPES = (
        ('question_posted', 'Question Posted'),
        # Add other types of notifications as needed
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_notifications', default='')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}"



class Follow(models.Model):
    follower = models.ForeignKey(User, related_name='following', on_delete=models.CASCADE)
    following = models.ForeignKey(User, related_name='followers', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')

    def __str__(self):
        return f"{self.follower} follows {self.following}"




class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    unique_username = models.CharField(max_length=150, unique=True)
    followers = models.ManyToManyField(User, related_name='user_follow', blank=True, default=None)

    def __str__(self):
        return self.user.username



# collage models start here 


class Space(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=False, default=None)

    def __str__(self):
        return self.name


class Collage_Image(models.Model):
    collage = models.ForeignKey(Space, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='collage_images/')
    

class CollageBooking(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    fullname = models.CharField(max_length=100)
    email = models.EmailField(max_length=254)
    parents = models.CharField(max_length=200, null=True, blank=True)
    mobile = models.IntegerField(null=True, blank=True)
    datetime = models.DateTimeField(auto_now_add=True)
    destination = models.CharField(max_length=300)
    message = models.TextField()

    def __str__(self):
        return self.fullname +'--'+ self.email
    

class Contact(models.Model):
    fullname = models.CharField(max_length=100)
    email = models.EmailField(max_length=254)
    subject = models.CharField(max_length=200)
    parents = models.CharField(max_length=200, null=True, blank=True)
    mobile = models.IntegerField(null=True, blank=True)
    message = models.TextField()

    def __str__(self):
        return self.fullname +'--'+ self.email
    



# chating models 

class Message(models.Model):
    sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"From {self.sender} to {self.receiver} at {self.timestamp}"
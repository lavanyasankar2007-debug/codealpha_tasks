
from django.db import models
from django.contrib.auth.models import User


# ---------------------------------
# 1. USER PROFILE
# ---------------------------------

class Profile(models.Model):

    THEME_CHOICES = [
        ('light', 'Light'),
        ('dark', 'Dark'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    bio = models.TextField(max_length=300, blank=True)

    profile_picture = models.ImageField(
        upload_to='profile_pics/',
        blank=True,
        null=True
    )

    is_private = models.BooleanField(default=False)

    theme = models.CharField(
        max_length=10,
        choices=THEME_CHOICES,
        default='light'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


# ---------------------------------
# 2. POSTS
# ---------------------------------

class Post(models.Model):

    AUDIENCE_CHOICES = [
        ('everyone', 'Everyone'),
        ('followers', 'Followers'),
        ('inner_circle', 'Inner Circle'),
    ]

    VIBE_CHOICES = [
        ('happy', 'Happy 😊'),
        ('grateful', 'Grateful 💗'),
        ('excited', 'Excited 🎉'),
        ('creative', 'Creative 🎨'),
        ('thoughtful', 'Thoughtful 💭'),
        ('calm', 'Calm 🌷'),
    ]

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='posts'
    )

    caption = models.TextField(max_length=2000, blank=True)

    image = models.ImageField(
        upload_to='post_images/',
        blank=True,
        null=True
    )

    audience = models.CharField(
        max_length=20,
        choices=AUDIENCE_CHOICES,
        default='everyone'
    )

    vibe = models.CharField(
        max_length=20,
        choices=VIBE_CHOICES,
        blank=True,
        default=''
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Post by {self.author.username}"


# ---------------------------------
# 3. LIKES
# ---------------------------------

class Like(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='likes'
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='likes'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_post_like'
            )
        ]

    def __str__(self):
        return f"{self.user.username} liked a post"


# ---------------------------------
# 4. COMMENTS
# ---------------------------------

class Comment(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='comments'
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments'
    )

    content = models.TextField(max_length=500)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.user.username}"


# ---------------------------------
# 5. FOLLOW SYSTEM
# ---------------------------------

class Follow(models.Model):

    PENDING = 'pending'
    ACCEPTED = 'accepted'

    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (ACCEPTED, 'Accepted'),
    ]

    follower = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='following_relations'
    )

    following = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='follower_relations'
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default=PENDING
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['follower', 'following'],
                name='unique_follow_relation'
            )
        ]

    def __str__(self):
        return f"{self.follower.username} -> {self.following.username}"


# ---------------------------------
# 6. KEEPS - SAVED POSTS
# ---------------------------------

class SavedPost(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='saved_posts'
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='saved_by'
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_saved_post'
            )
        ]

        ordering = ['-saved_at']

    def __str__(self):
        return f"{self.user.username} saved a post"


# ---------------------------------
# 7. RIPPLE - RESHARING POSTS
# ---------------------------------

class Ripple(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='ripples'
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='ripple_entries'
    )

    message = models.CharField(max_length=280, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_user_ripple'
            )
        ]

        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} rippled a post"


# ---------------------------------
# 8. INNER CIRCLE - CLOSE FRIENDS
# ---------------------------------

class CloseFriend(models.Model):

    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='close_friends'
    )

    friend = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='added_by'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['owner', 'friend'],
                name='unique_close_friend'
            )
        ]

    def __str__(self):
        return f"{self.owner.username} added {self.friend.username}"


# ---------------------------------
# 9. STARCHAT - PRIVATE MESSAGES
# ---------------------------------

class Message(models.Model):

    sender = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_messages'
    )

    receiver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_messages'
    )

    content = models.TextField(max_length=2000)

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username}"


# ---------------------------------
# 10. FRNDING NOTIFICATIONS
# ---------------------------------

class Notification(models.Model):

    recipient = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    actor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='sent_notifications'
    )

    message = models.CharField(max_length=255)
    target_url = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.actor.username}: {self.message}"


# ---------------------------------
# 11. FRNDING STORIES
# ---------------------------------

class Story(models.Model):

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='stories'
    )

    text = models.CharField(max_length=300, blank=True)

    image = models.ImageField(
        upload_to='story_images/',
        blank=True,
        null=True
    )

    audience = models.CharField(
        max_length=20,
        choices=Post.AUDIENCE_CHOICES,
        default='everyone'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Story by {self.author.username}"


class StoryView(models.Model):

    story = models.ForeignKey(
        Story,
        on_delete=models.CASCADE,
        related_name='views'
    )

    viewer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='viewed_stories'
    )

    viewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['story', 'viewer'],
                name='unique_story_view'
            )
        ]


# ---------------------------------
# 12. EMOJI REACTIONS
# ---------------------------------

class PostReaction(models.Model):

    REACTION_CHOICES = [
        ('love', '❤️'),
        ('haha', '😂'),
        ('fire', '🔥'),
        ('wow', '😮'),
        ('sad', '😢'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='post_reactions'
    )

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='reactions'
    )

    reaction = models.CharField(
        max_length=10,
        choices=REACTION_CHOICES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'post'],
                name='unique_post_reaction'
            )
        ]


# ---------------------------------
# 13. INTERACTIVE POLLS
# ---------------------------------

class Poll(models.Model):

    post = models.OneToOneField(
        Post,
        on_delete=models.CASCADE,
        related_name='poll'
    )

    question = models.CharField(max_length=300)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question


class PollOption(models.Model):

    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='options'
    )

    text = models.CharField(max_length=150)

    def __str__(self):
        return self.text


class PollVote(models.Model):

    poll = models.ForeignKey(
        Poll,
        on_delete=models.CASCADE,
        related_name='votes'
    )

    option = models.ForeignKey(
        PollOption,
        on_delete=models.CASCADE,
        related_name='votes'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='poll_votes'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['poll', 'user'],
                name='unique_user_poll_vote'
            )
        ]

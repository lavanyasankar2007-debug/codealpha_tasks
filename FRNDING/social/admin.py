from django.contrib import admin
from .models import (
    Profile, Post, Like, Comment, Follow,
    SavedPost, Ripple, CloseFriend
)

admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(Like)
admin.site.register(Comment)
admin.site.register(Follow)
admin.site.register(SavedPost)
admin.site.register(Ripple)
admin.site.register(CloseFriend)
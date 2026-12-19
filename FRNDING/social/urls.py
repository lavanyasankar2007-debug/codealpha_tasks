from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('feed/', views.feed, name='feed'),
    path('memory-lane/', views.memory_lane, name='memory_lane'),

    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('u/<str:username>/', views.profile_view, name='profile'),

    path('post/create/', views.create_post, name='create_post'),
    path('post/<int:post_id>/delete/', views.delete_post, name='delete_post'),

    path('post/<int:post_id>/like/', views.toggle_like, name='toggle_like'),
    path('post/<int:post_id>/react/',views.toggle_reaction,name='toggle_reaction'),
    path('post/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path('comment/<int:comment_id>/delete/', views.delete_comment, name='delete_comment'),

    path('post/<int:post_id>/keep/', views.toggle_keep, name='toggle_keep'),
    path('post/<int:post_id>/ripple/', views.toggle_ripple, name='toggle_ripple'),
    path('my-ripples/', views.my_ripples, name='my_ripples'),

    path('keeps/', views.keeps_view, name='keeps'),
    path('u/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
    path('u/<str:username>/followers/', views.followers_list, name='followers_list'),
    path('u/<str:username>/following/', views.following_list, name='following_list'),
    path('follow-requests/', views.follow_requests, name='follow_requests'),
    path('follow-request/<int:request_id>/respond/', views.respond_follow_request, name='respond_follow_request'),
    path('follow-back/<int:request_id>/', views.follow_back_request, name='follow_back_request'),
    path('search/', views.search_users, name='search_users'),
    path('search/suggestions/', views.user_suggestions, name='user_suggestions'),
    path('inner-circle/', views.manage_inner_circle, name='manage_inner_circle'),
    path('inner-circle/remove/<int:friend_id>/', views.remove_inner_friend, name='remove_inner_friend'),
    path('inner-circle/suggestions/', views.inner_circle_suggestions, name='inner_circle_suggestions'),
    path('inbox/', views.inbox, name='inbox'),
    path('chat/<str:username>/', views.chat_view, name='chat_view'),
    path('notifications/', views.notifications_view, name='notifications'),
    path('stories/', views.stories_view, name='stories'),
    path('stories/create/', views.create_story, name='create_story'),
    path('stories/<int:story_id>/', views.view_story, name='view_story'),
    path('stories/<int:story_id>/viewers/', views.story_viewers, name='story_viewers'),
    path('poll/<int:poll_id>/vote/',views.vote_poll,name='vote_poll'),
]
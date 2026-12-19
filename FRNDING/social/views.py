from django.http import JsonResponse
from django.urls import reverse

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
from datetime import timedelta


from .models import (
    Profile, Post, Follow, CloseFriend,
    Like, Comment, SavedPost, Ripple,
    Message, Notification,
    Story, StoryView,
    PostReaction,
    Poll, PollOption, PollVote
)


from .forms import RegistrationForm, ProfileForm, PostForm


# ---------------------------------
# POST VISIBILITY
# ---------------------------------

def can_view_post(viewer, post):

    if viewer.is_authenticated and viewer == post.author:
        return True

    author_profile = Profile.objects.filter(
        user=post.author
    ).first()

    is_private = (
        author_profile.is_private
        if author_profile else False
    )

    is_following = False
    is_inner_friend = False

    if viewer.is_authenticated:
        is_following = Follow.objects.filter(
            follower=viewer,
            following=post.author,
            status=Follow.ACCEPTED
        ).exists()

        is_inner_friend = CloseFriend.objects.filter(
            owner=post.author,
            friend=viewer
        ).exists()

    if post.audience == 'inner_circle':
        return is_following and is_inner_friend
    if post.audience == 'followers':
        return is_following

    if is_private:
        return is_following

    return post.audience == 'everyone'


# ---------------------------------
# HOME PAGE
# ---------------------------------

def home(request):

    posts = Post.objects.filter(
        audience='everyone',
        author__profile__is_private=False
    ).select_related(
        'author', 'author__profile'
    )[:12]

    return render(request, 'home.html', {
        'posts': posts
    })


# ---------------------------------
# SOCIAL FEED
# ---------------------------------

@login_required
def feed(request):

    all_posts = Post.objects.select_related(
        'author', 'author__profile'
    ).prefetch_related(
        'likes', 'comments', 'ripple_entries',
        'reactions', 'saved_by'
    )

    visible_posts = [
        post for post in all_posts
        if can_view_post(request.user, post)
    ]

    for post in visible_posts:

        author_profile = Profile.objects.filter(
            user=post.author
        ).first()

        post.user_has_liked = post.likes.filter(
            user=request.user
        ).exists()

        post.user_has_saved = post.saved_by.filter(
            user=request.user
        ).exists()

        post.user_has_rippled = post.ripple_entries.filter(
            user=request.user
        ).exists()

        post.can_ripple = (
            post.author != request.user
            and post.audience == 'everyone'
            and author_profile is not None
            and not author_profile.is_private
        )

        # POLL DISPLAY DATA
        post.poll_data = None

        poll = Poll.objects.filter(post=post).first()

        if poll:
            user_vote = PollVote.objects.filter(
                poll=poll,
                user=request.user
            ).first()

            poll_options = []

            for option in poll.options.all():
                poll_options.append({
                    'id': option.id,
                    'text': option.text,
                    'count': option.votes.count(),
                    'selected': (
                        user_vote is not None
                        and user_vote.option_id == option.id
                    ),
                })

            post.poll_data = {
                'id': poll.id,
                'question': poll.question,
                'options': poll_options,
                'total_votes': poll.votes.count(),
                'has_voted': user_vote is not None,
            }

        # EMOJI REACTION STATUS
        all_reactions = post.reactions.all()

        post.reaction_summary = []

        for code, emoji in PostReaction.REACTION_CHOICES:

            count = sum(
                1 for reaction in all_reactions
                if reaction.reaction == code
            )

            selected = any(
                reaction.user_id == request.user.id
                and reaction.reaction == code
                for reaction in all_reactions
            )

            post.reaction_summary.append({
                'code': code,
                'emoji': emoji,
                'count': count,
                'selected': selected,
            })

        post.ripplers = post.ripple_entries.select_related(
            'user'
        )[:3]

    return render(request, 'feed.html', {
        'posts': visible_posts,
        'reaction_choices': PostReaction.REACTION_CHOICES,
    })


@login_required
def memory_lane(request):
    memories = Post.objects.filter(
        author=request.user
    ).order_by('-created_at')

    today = timezone.localdate()

    on_this_day = memories.filter(
        created_at__month=today.month,
        created_at__day=today.day
    ).exclude(
        created_at__year=today.year
    )

    return render(request, 'memory_lane.html', {
        'memories': memories,
        'on_this_day': on_this_day,
    })


# ---------------------------------
# REGISTRATION
# ---------------------------------

def register(request):

    if request.user.is_authenticated:
        return redirect('feed')

    form = RegistrationForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():

        user = form.save()

        Profile.objects.get_or_create(user=user)

        login(request, user)

        messages.success(
            request,
            'Welcome to FRNDING! ✦'
        )

        return redirect('feed')

    return render(request, 'register.html', {
        'form': form
    })


# ---------------------------------
# LOGIN
# ---------------------------------

def user_login(request):

    if request.user.is_authenticated:
        return redirect('feed')

    form = AuthenticationForm(
        request,
        data=request.POST or None
    )

    if request.method == 'POST' and form.is_valid():

        login(request, form.get_user())

        messages.success(
            request,
            'Welcome back!'
        )

        return redirect('feed')

    return render(request, 'login.html', {
        'form': form
    })


# ---------------------------------
# LOGOUT
# ---------------------------------

@login_required
@require_POST
def user_logout(request):

    logout(request)

    return redirect('home')


# ---------------------------------
# CREATE POST
# ---------------------------------


@login_required
def create_post(request):

    form = PostForm(
        request.POST or None,
        request.FILES or None
    )

    if request.method == 'POST' and form.is_valid():

        poll_question = request.POST.get('poll_question', '').strip()
        poll_options = [
            option.strip()
            for option in request.POST.getlist('poll_options')
            if option.strip()
        ]

        # Validate poll
        if poll_question and len(poll_options) < 2:
            messages.error(
                request,
                'A poll needs at least 2 options.'
            )
            return render(request, 'create_post.html', {
                'form': form
            })

        if poll_question and len(poll_options) > 4:
            messages.error(
                request,
                'A poll can have a maximum of 4 options.'
            )
            return render(request, 'create_post.html', {
                'form': form
            })

        if not poll_question and poll_options:
            messages.error(
                request,
                'Please enter a poll question.'
            )
            return render(request, 'create_post.html', {
                'form': form
            })

        post = form.save(commit=False)
        post.author = request.user
        post.save()

        # Create poll if question is provided
        if poll_question:
            poll = Poll.objects.create(
                post=post,
                question=poll_question
            )

            for option in poll_options:
                PollOption.objects.create(
                    poll=poll,
                    text=option
                )

        messages.success(
            request,
            'Your moment is now in your universe! ✦'
        )

        return redirect('feed')

    return render(request, 'create_post.html', {
        'form': form
    })

# ---------------------------------
# VOTE IN POLL
# ---------------------------------

@login_required
@require_POST
def vote_poll(request, poll_id):

    poll = get_object_or_404(Poll, pk=poll_id)
    post = poll.post

    if not can_view_post(request.user, post):
        messages.error(request, "You cannot access this poll.")
        return redirect('feed')

    option_id = request.POST.get('option')

    option = get_object_or_404(
        PollOption,
        pk=option_id,
        poll=poll
    )

    existing_vote = PollVote.objects.filter(
        poll=poll,
        user=request.user
    ).first()

    if existing_vote:
        existing_vote.option = option
        existing_vote.save()
    else:
        PollVote.objects.create(
            poll=poll,
            option=option,
            user=request.user
        )

    return redirect('feed')


# ---------------------------------
# DELETE POST
# ---------------------------------

@login_required
@require_POST
def delete_post(request, post_id):

    post = get_object_or_404(
        Post,
        pk=post_id,
        author=request.user
    )

    post.delete()

    messages.success(
        request,
        'Post deleted successfully.'
    )

    return redirect('feed')


# ---------------------------------
# EDIT PROFILE
# ---------------------------------

@login_required
def edit_profile(request):

    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    form = ProfileForm(
        request.POST or None,
        request.FILES or None,
        instance=profile
    )

    if request.method == 'POST' and form.is_valid():

        form.save()

        messages.success(
            request,
            'Your profile has been updated!'
        )

        return redirect(
            'profile',
            username=request.user.username
        )

    return render(request, 'edit_profile.html', {
        'form': form
    })


# ---------------------------------
# PROFILE PAGE
# ---------------------------------

def profile_view(request, username):
    profile_user = get_object_or_404(User, username=username)

    profile, created = Profile.objects.get_or_create(
        user=profile_user
    )

    is_owner = (
        request.user.is_authenticated
        and request.user == profile_user
    )

    is_following = False
    has_pending_request = False
    is_inner_friend = False
    follows_you=False

    if request.user.is_authenticated and not is_owner:

        is_following = Follow.objects.filter(
            follower=request.user,
            following=profile_user,
            status=Follow.ACCEPTED
        ).exists()

        has_pending_request = Follow.objects.filter(
            follower=request.user,
            following=profile_user,
            status=Follow.PENDING
        ).exists()

        is_inner_friend = CloseFriend.objects.filter(
            owner=profile_user,
            friend=request.user
        ).exists()
        follows_you = Follow.objects.filter(
            follower=profile_user,
            following=request.user,
            status=Follow.ACCEPTED
        ).exists()

    can_view_profile = (
        is_owner
        or not profile.is_private
        or is_following
    )

    visible_posts = []

    if can_view_profile:
        user_posts = Post.objects.filter(
            author=profile_user
        ).select_related('author').prefetch_related(
            'likes', 'comments'
        )

        for post in user_posts:
            if can_view_post(request.user, post):
                visible_posts.append(post)

    followers_count = Follow.objects.filter(
        following=profile_user,
        status=Follow.ACCEPTED
    ).count()

    following_count = Follow.objects.filter(
        follower=profile_user,
        status=Follow.ACCEPTED
    ).count()

    return render(request, 'profile.html', {
        'profile_user': profile_user,
        'profile': profile,
        'is_owner': is_owner,
        'is_following': is_following,
        'has_pending_request': has_pending_request,
        'can_view_profile': can_view_profile,
        'posts': visible_posts,
        'followers_count': followers_count,
        'following_count': following_count,
        'follows_you': follows_you,
    })

# ---------------------------------
# LIKE / UNLIKE
# ---------------------------------


@login_required
@require_POST
def toggle_like(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if not can_view_post(request.user, post):
        messages.error(request, 'You cannot access this post.')
        return redirect('feed')

    like = Like.objects.filter(
        user=request.user,
        post=post
    )

    if like.exists():
        like.delete()
    else:
        Like.objects.create(
            user=request.user,
            post=post
        )

        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                actor=request.user,
                message="liked your post. ❤️",
                target_url=reverse('feed')
            )

    return redirect('feed')



# ---------------------------------
# ADD COMMENT
# ---------------------------------

# ---------------------------------
# EMOJI REACTIONS
# ---------------------------------

@login_required
@require_POST
def toggle_reaction(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if not can_view_post(request.user, post):
        messages.error(request, "You cannot access this post.")
        return redirect('feed')

    reaction = request.POST.get('reaction', '')

    valid_reactions = dict(PostReaction.REACTION_CHOICES)

    if reaction not in valid_reactions:
        messages.error(request, "Invalid reaction.")
        return redirect('feed')

    existing = PostReaction.objects.filter(
        user=request.user,
        post=post
    ).first()

    if existing:
        if existing.reaction == reaction:
            existing.delete()
        else:
            existing.reaction = reaction
            existing.save()
    else:
        PostReaction.objects.create(
            user=request.user,
            post=post,
            reaction=reaction
        )

    return redirect(f"{reverse('feed')}#post-{post.id}")



@login_required
@require_POST
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)

    if not can_view_post(request.user, post):
        messages.error(request, 'You cannot access this post.')
        return redirect('feed')

    content = request.POST.get('content', '').strip()

    if content and len(content) <= 500:
        Comment.objects.create(
            user=request.user,
            post=post,
            content=content
        )

        if post.author != request.user:
            Notification.objects.create(
                recipient=post.author,
                actor=request.user,
                message="commented on your post. 💬",
                target_url=reverse('feed')
            )

        messages.success(request, 'Comment added! ✦')
    else:
        messages.error(
            request,
            'Enter a comment of up to 500 characters.'
        )

    return redirect('feed')


# ---------------------------------
# DELETE COMMENT
# ---------------------------------

@login_required
@require_POST
def delete_comment(request, comment_id):

    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        user=request.user
    )

    comment.delete()

    messages.success(request, 'Comment deleted.')

    return redirect('feed')


# ---------------------------------
# KEEPS - SAVE POSTS
# ---------------------------------

@login_required
@require_POST
def toggle_keep(request, post_id):

    post = get_object_or_404(Post, pk=post_id)

    if not can_view_post(request.user, post):

        messages.error(
            request,
            'You cannot save this post.'
        )

        return redirect('feed')

    saved = SavedPost.objects.filter(
        user=request.user,
        post=post
    )

    if saved.exists():

        saved.delete()

        messages.success(
            request,
            'Removed from Keeps.'
        )

    else:

        SavedPost.objects.create(
            user=request.user,
            post=post
        )

        messages.success(
            request,
            'Added to Keeps! ✦'
        )

    if request.POST.get('next') == 'keeps':
        return redirect('keeps')

    return redirect('feed')


# ---------------------------------
# RIPPLE - RESHARE POSTS
# ---------------------------------

@login_required
@require_POST
def toggle_ripple(request, post_id):

    post = get_object_or_404(Post, pk=post_id)

    author_profile = Profile.objects.filter(
        user=post.author
    ).first()

    if not can_view_post(request.user, post):

        messages.error(
            request,
            'You cannot access this post.'
        )

        return redirect('feed')

    if (
        post.author == request.user
        or post.audience != 'everyone'
        or author_profile is None
        or author_profile.is_private
    ):

        messages.error(
            request,
            'Only public posts from public accounts can be rippled.'
        )

        return redirect('feed')

    ripple = Ripple.objects.filter(
        user=request.user,
        post=post
    )

    if ripple.exists():

        ripple.delete()

        messages.success(
            request,
            'Ripple removed.'
        )

    else:

        Ripple.objects.create(
            user=request.user,
            post=post,
            message=request.POST.get(
                'message', ''
            ).strip()[:280]
        )

        messages.success(
            request,
            'You made a Ripple! ✦'
        )

    return redirect('feed')


# ---------------------------------
# KEEPS COLLECTION
# ---------------------------------

@login_required
def keeps_view(request):

    saved_posts = SavedPost.objects.filter(
        user=request.user
    ).select_related(
        'post',
        'post__author',
        'post__author__profile'
    )

    visible_saves = [
        saved for saved in saved_posts
        if can_view_post(request.user, saved.post)
    ]

    return render(request, 'keeps.html', {
        'saved_posts': visible_saves
    })
# ---------------------------------
# FOLLOW / UNFOLLOW
# ---------------------------------



@login_required
@require_POST
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)

    if target == request.user:
        messages.error(request, "You cannot follow yourself.")
        return redirect('profile', username=username)

    target_profile, created = Profile.objects.get_or_create(
        user=target
    )

    existing = Follow.objects.filter(
        follower=request.user,
        following=target
    ).first()

    if existing:
        existing.delete()
        messages.success(request, "Follow removed.")

    else:
        status = (
            Follow.PENDING
            if target_profile.is_private
            else Follow.ACCEPTED
        )

        Follow.objects.create(
            follower=request.user,
            following=target,
            status=status
        )

        notification_url = (
            reverse('follow_requests')
            if status == Follow.PENDING
            else reverse(
                'profile',
                kwargs={'username': request.user.username}
            )
        )

        Notification.objects.create(
            recipient=target,
            actor=request.user,
            message=(
                "sent you a follow request. ✦"
                if status == Follow.PENDING
                else "started following you. 💗"
            ),
            target_url=notification_url
        )

        if status == Follow.PENDING:
            messages.success(request, "Follow request sent! ✦")
        else:
            messages.success(
                request,
                "You are now following this user! ✦"
            )

    return redirect('profile', username=username)


# ---------------------------------
# VIEW FOLLOW REQUESTS
# ---------------------------------


@login_required
def follow_requests(request):
    requests = Follow.objects.filter(
        following=request.user,
        status__in=[Follow.PENDING, Follow.ACCEPTED]
    ).select_related('follower')

    for item in requests:
        item.follow_back_status = Follow.objects.filter(
            follower=request.user,
            following=item.follower
        ).values_list('status', flat=True).first()

    return render(request, 'follow_requests.html', {
        'follow_requests': requests
    })


@login_required
@require_POST
def respond_follow_request(request, request_id):
    follow_request = get_object_or_404(
        Follow,
        pk=request_id,
        following=request.user,
        status=Follow.PENDING
    )

    action = request.POST.get('action')

    if action == 'accept':
        follow_request.status = Follow.ACCEPTED
        follow_request.save(update_fields=['status'])
        messages.success(request, "Follow request accepted! ✦")

    elif action == 'reject':
        follow_request.delete()
        messages.success(request, "Follow request rejected.")

    return redirect('follow_requests')


@login_required
@require_POST
def follow_back_request(request, request_id):
    original_request = get_object_or_404(
        Follow,
        pk=request_id,
        following=request.user,
        status=Follow.ACCEPTED
    )

    target = original_request.follower

    profile, created = Profile.objects.get_or_create(user=target)

    existing = Follow.objects.filter(
        follower=request.user,
        following=target
    ).first()

    if not existing:
        Follow.objects.create(
            follower=request.user,
            following=target,
            status=Follow.PENDING if profile.is_private else Follow.ACCEPTED
        )
        messages.success(request, "Follow back successful! ✦")
    else:
        messages.info(request, "You already have a follow relationship.")

    return redirect('follow_requests')

@login_required
def search_users(request):
    query = request.GET.get('q', '').strip()

    results = User.objects.none()

    if query:
        results = User.objects.filter(
            username__icontains=query
        ).exclude(
            id=request.user.id
        ).order_by('username')[:30]

    return render(request, 'search_users.html', {
        'results': results,
        'query': query
    })
# LIVE USERNAME SUGGESTIONS

@login_required
def user_suggestions(request):
    query = request.GET.get('q', '').strip()

    results = []

    if query:
        users = User.objects.filter(
            username__istartswith=query
        ).exclude(
            id=request.user.id
        ).order_by('username')[:8]

        for person in users:
            results.append({
                'username': person.username,
                'url': reverse(
                    'profile',
                    kwargs={'username': person.username}
                )
            })

    return JsonResponse({
        'results': results
    })
@login_required
def followers_list(request, username):
    profile_user = get_object_or_404(User, username=username)

    profile = Profile.objects.filter(user=profile_user).first()

    if profile and profile.is_private and request.user != profile_user:
        is_approved = Follow.objects.filter(
            follower=request.user,
            following=profile_user,
            status=Follow.ACCEPTED
        ).exists()

        if not is_approved:
            messages.error(request, "You need to follow this private account to view its connections.")
            return redirect('profile', username=username)

    followers = User.objects.filter(
        following_relations__following=profile_user,
        following_relations__status=Follow.ACCEPTED
    ).distinct()

    return render(request, 'connections.html', {
        'profile_user': profile_user,
        'people': followers,
        'heading': 'Followers'
    })


@login_required
def following_list(request, username):
    profile_user = get_object_or_404(User, username=username)

    profile = Profile.objects.filter(user=profile_user).first()

    if profile and profile.is_private and request.user != profile_user:
        is_approved = Follow.objects.filter(
            follower=request.user,
            following=profile_user,
            status=Follow.ACCEPTED
        ).exists()

        if not is_approved:
            messages.error(request, "You need to follow this private account to view its connections.")
            return redirect('profile', username=username)

    following = User.objects.filter(
        follower_relations__follower=profile_user,
        follower_relations__status=Follow.ACCEPTED
    ).distinct()

    return render(request, 'connections.html', {
        'profile_user': profile_user,
        'people': following,
        'heading': 'Following'
    })
@login_required
def manage_inner_circle(request):

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()

        if not username:
            messages.error(
                request,
                "Please select an accepted follower."
            )
            return redirect('manage_inner_circle')

        friend = User.objects.filter(
            username=username
        ).first()

        if not friend:
            messages.error(request, "User not found.")

        elif friend == request.user:
            messages.error(request, "You cannot add yourself!")

        else:
            is_follower = Follow.objects.filter(
                follower=friend,
                following=request.user,
                status=Follow.ACCEPTED
            ).exists()

            if not is_follower:
                messages.error(
                    request,
                    "Only your accepted followers can join your Inner Circle."
                )
            else:
                CloseFriend.objects.get_or_create(
                    owner=request.user,
                    friend=friend
                )

                messages.success(
                    request,
                    f"@{friend.username} added to your Inner Circle! ✦"
                )

        return redirect('manage_inner_circle')

    inner_friends = CloseFriend.objects.filter(
        owner=request.user
    ).select_related('friend')

    return render(request, 'inner_circle.html', {
        'inner_friends': inner_friends
    })

@login_required
@require_POST
def remove_inner_friend(request, friend_id):

    CloseFriend.objects.filter(
        owner=request.user,
        friend_id=friend_id
    ).delete()

    messages.success(request, "Removed from your Inner Circle.")

    return redirect('manage_inner_circle')
@login_required
def inner_circle_suggestions(request):

    query = request.GET.get('q', '').strip()
    results = []

    if query:
        followers = User.objects.filter(
            following_relations__following=request.user,
            following_relations__status=Follow.ACCEPTED,
            username__istartswith=query
        ).exclude(
            id=request.user.id
        ).distinct().order_by('username')[:8]

        for person in followers:
            results.append({
                'username': person.username
            })

    return JsonResponse({
        'results': results
    })

@login_required
def inbox(request):
    from django.db.models import Q

    messages_list = Message.objects.filter(
        Q(sender=request.user) | Q(receiver=request.user)
    ).select_related('sender', 'receiver').order_by('-created_at')

    conversations = {}
    for message in messages_list:
        other_user = (
            message.receiver if message.sender == request.user
            else message.sender
        )
        if other_user.id not in conversations:
            conversations[other_user.id] = {
                'user': other_user,
                'last_message': message,
                'unread': Message.objects.filter(
                    sender=other_user,
                    receiver=request.user,
                    is_read=False
                ).count()
            }

    return render(request, 'inbox.html', {
        'conversations': conversations.values()
    })



@login_required
def chat_view(request, username):
    other_user = get_object_or_404(User, username=username)

    if other_user == request.user:
        messages.error(request, "You cannot chat with yourself.")
        return redirect('inbox')

    mutual_connection = (
        Follow.objects.filter(
            follower=request.user,
            following=other_user,
            status=Follow.ACCEPTED
        ).exists()
        and
        Follow.objects.filter(
            follower=other_user,
            following=request.user,
            status=Follow.ACCEPTED
        ).exists()
    )

    if not mutual_connection:
        messages.error(
            request,
            "You can only message people who mutually follow you. ✦"
        )
        return redirect('profile', username=username)

    from django.db.models import Q

    chat_messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user) |
        Q(sender=other_user, receiver=request.user)
    ).select_related('sender', 'receiver').order_by('created_at')

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()

        if content:
            Message.objects.create(
                sender=request.user,
                receiver=other_user,
                content=content
            )

            Notification.objects.create(
                recipient=other_user,
                actor=request.user,
                message="sent you a message. ✉",
                target_url=reverse(
                    'chat_view',
                    kwargs={'username': request.user.username}
                )
            )

        return redirect('chat_view', username=username)

    Message.objects.filter(
        sender=other_user,
        receiver=request.user,
        is_read=False
    ).update(is_read=True)

    return render(request, 'chat.html', {
        'other_user': other_user,
        'chat_messages': chat_messages
    })


@login_required
def notifications_view(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).select_related('actor')

    unread_count = notifications.filter(is_read=False).count()

    if request.method == 'POST':
        notifications.filter(is_read=False).update(is_read=True)
        return redirect('notifications')

    return render(request, 'notifications.html', {
        'notifications': notifications,
        'unread_count': unread_count,
    })

# ---------------------------------
# 14. FRNDING STORIES
# ---------------------------------

@login_required
def stories_view(request):
    active_stories = Story.objects.filter(
        created_at__gte=timezone.now() - timedelta(hours=24)
    ).select_related('author', 'author__profile').prefetch_related('views')

    visible_stories = []

    for story in active_stories:
        if can_view_story(request.user, story):
            visible_stories.append(story)

    return render(request, 'stories.html', {
        'stories': visible_stories
    })


@login_required
def create_story(request):
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        image = request.FILES.get('image')
        audience = request.POST.get('audience', 'everyone')

        if not text and not image:
            messages.error(request, "Add text or an image to your story.")
            return redirect('create_story')

        if audience not in dict(Post.AUDIENCE_CHOICES):
            audience = 'everyone'

        Story.objects.create(
            author=request.user,
            text=text,
            image=image,
            audience=audience
        )

        messages.success(request, "Your story was shared! ✨")
        return redirect('stories')

    return render(request, 'create_story.html')


@login_required
def view_story(request, story_id):
    story = get_object_or_404(
        Story,
        pk=story_id,
        created_at__gte=timezone.now() - timedelta(hours=24)
    )

    if not can_view_story(request.user, story):
        messages.error(request, "You cannot view this story.")
        return redirect('stories')

    if story.author != request.user:
        StoryView.objects.get_or_create(
            story=story,
            viewer=request.user
        )

    return render(request, 'view_story.html', {
        'story': story
    })


@login_required
def story_viewers(request, story_id):
    story = get_object_or_404(
        Story,
        pk=story_id,
        author=request.user
    )

    viewers = StoryView.objects.filter(
        story=story
    ).select_related('viewer')

    return render(request, 'story_viewers.html', {
        'story': story,
        'viewers': viewers
    })


def can_view_story(viewer, story):

    if viewer == story.author:
        return True

    author_profile = Profile.objects.filter(
        user=story.author
    ).first()

    is_private = (
        author_profile.is_private
        if author_profile else False
    )

    is_following = Follow.objects.filter(
        follower=viewer,
        following=story.author,
        status=Follow.ACCEPTED
    ).exists()

    is_inner_friend = CloseFriend.objects.filter(
        owner=story.author,
        friend=viewer
    ).exists()

    if story.audience == 'inner_circle':
        return is_following and is_inner_friend

    if story.audience == 'followers':
        return is_following

    if is_private:
        return is_following

    return story.audience == 'everyone'

@login_required
def my_ripples(request):

    ripples = Ripple.objects.filter(
        user=request.user
    ).select_related(
        'post',
        'post__author',
        'post__author__profile',
        'post__poll'
    ).prefetch_related(
        'post__likes',
        'post__comments',
        'post__poll__options',
        'post__poll__votes'
    )

    for ripple in ripples:
        poll = getattr(ripple.post, 'poll', None)

        ripple.poll_data = None

        if poll:
            ripple.poll_data = {
                'question': poll.question,
                'options': [
                    {
                        'text': option.text,
                        'count': option.votes.count(),
                    }
                    for option in poll.options.all()
                ],
                'total_votes': poll.votes.count(),
            }

    return render(
        request,
        'my_ripples.html',
        {'ripples': ripples}
    )

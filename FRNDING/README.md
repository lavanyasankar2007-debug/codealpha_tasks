# FRNDING – Social Media Platform

**Connect. Share. Stay Close.**

FRNDING is a Django-based social media web application designed to help users connect, share experiences, and interact through posts, stories, polls, and private messaging.

The platform provides features such as user profiles, follow requests, notifications, content sharing, and privacy controls, offering users an interactive social networking experience.

## Features

### User Management
- User registration, login, and logout.
- Personal profile creation and editing.
- Light and dark theme options.
- Private account support.

### Posts and Interactions
- Create text and image posts.
- Like and comment on posts.
- Emoji reactions and vibe tags.
- Control post audience visibility.
- Share posts through the Ripple feature.

### Social Connections
- Follow and unfollow users.
- Send and manage follow requests.
- View followers and following lists.
- Inner Circle functionality.

### Stories
- Share stories.
- View stories posted by other users.
- Track story viewers.
- Apply audience visibility controls.

### Polls
- Create polls with multiple options.
- Vote on available poll options.
- View voting results.

### Messaging and Notifications
- Send private messages to other users.
- Receive notifications for social interactions.
- View and manage notification updates.

### Additional Features
- Save posts using Keeps.
- View shared posts through My Ripples.
- Search for users and content.
- Memory Lane feature.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Django | Web framework |
| SQLite | Database |
| HTML | Page structure |
| CSS | Styling and responsive layouts |
| JavaScript | Client-side interactions |
| Pillow | Image handling |

## Project Structure

```text
CodeAlpha_SocialMediaPlatform/
│
├── frnding/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── social/
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── ...
│
├── static/
│   └── css/
│
├── templates/
│
├── .gitignore
├── manage.py
└── requirements.txt
```

## Installation and Setup

Follow these steps to run the project locally.

### 1. Clone the Repository

```bash
git clone https://github.com/lavanyasankar2007-debug/CodeAlpha_SocialMediaPlatform.git
```


### 2. Navigate to the Project Directory

```bash
cd CodeAlpha_SocialMediaPlatform
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Virtual Environment

**For Windows PowerShell:**

If script execution is blocked, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply Database Migrations

```bash
python manage.py migrate
```

### 7. Start the Development Server

```bash
python manage.py runserver
```

Open the following address in your browser:

```text
http://127.0.0.1:8000/
```

## Security

- Sensitive configuration values are handled through environment variables.
- Database files, virtual environments, media uploads, and environment files are excluded from version control using `.gitignore`.

## Project Objective

The objective of FRNDING is to develop a functional social networking platform using Django while gaining practical experience in backend development, database management, authentication, user interaction, and web application design.

## Developer

**Lavanya J**

Computer Science and Engineering

## Internship

Developed as part of the **CodeAlpha Full Stack Development Internship**.

---

**FRNDING – Connect. Share. Stay Close.**
# SQL Learning Platform

An interactive gamified SQL learning platform built with React, Django REST Framework, PostgreSQL, Redis, and Docker.

## Features

### Authentication
- JWT Authentication
- HttpOnly Cookie Security
- User Registration & Login
- Token Refresh Flow

### Learning System
- Structured SQL Levels
- Progress Tracking
- Query Validation
- SQL Sandbox Environment
- Interactive Challenges

### Gamification
- XP System
- Level Progression
- Achievement Unlocks
- Daily Challenges
- Streak Tracking
- Leaderboards
- Coin Rewards

### AI Tutor
- Socratic Learning Assistant
- SQL Query Guidance
- Hint Generation
- Learning Recommendations

### Analytics
- Learning Insights
- Progress Dashboard
- Challenge Statistics
- Performance Metrics

### Notifications
- Real-time Notifications
- Read/Unread Tracking
- User Preferences

---

## Technology Stack

### Frontend
- React
- React Router
- Zustand
- React Query
- Axios
- Vite

### Backend
- Django
- Django REST Framework
- Simple JWT
- PostgreSQL
- Redis

### Infrastructure
- Docker
- Docker Compose
- Gunicorn
- Nginx
- WhiteNoise

---

## Project Structure

```text
sql-learning-platform/
│
├── backend/
│   ├── apps/
│   │   ├── authentication/
│   │   ├── profiles/
│   │   ├── levels/
│   │   ├── progress/
│   │   ├── gamification/
│   │   ├── achievements/
│   │   ├── challenges/
│   │   ├── leaderboards/
│   │   ├── sandbox/
│   │   ├── ai_tutor/
│   │   ├── notifications/
│   │   └── analytics/
│   │
│   └── config/
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── tests/
│
└── docker-compose.yml
```

---

## Local Development

### Clone Repository

```bash
git clone https://github.com/AnnamDhanush14/Sql-Learning-Platform.git
cd Sql-Learning-Platform
```

### Configure Environment

Create a `.env` file using:

```bash
cp .env.example .env
```

Fill in required values:

```env
SECRET_KEY=your_secret_key

DEBUG=True

DATABASE_URL=postgresql://user:password@db:5432/sqllearning

REDIS_URL=redis://redis:6379/1

CORS_ALLOWED_ORIGINS=http://localhost:5173

VITE_API_URL=http://localhost:8000/api/v1
```

---

## Run With Docker

```bash
docker compose up --build
```

Frontend:

```text
http://localhost:5173
```

Backend:

```text
http://localhost:8000
```

Admin Panel:

```text
http://localhost:8000/admin
```

---

## Available Modules

| Module | Status |
|----------|----------|
| Authentication | ✅ |
| Profiles | ✅ |
| Levels | ✅ |
| Progress | ✅ |
| Gamification | ✅ |
| Achievements | ✅ |
| Challenges | ✅ |
| Leaderboards | ✅ |
| SQL Sandbox | ✅ |
| AI Tutor | ✅ |
| Notifications | ✅ |
| Analytics | ✅ |

---

## Testing

Backend:

```bash
python manage.py test
```

Frontend:

```bash
npm test
```

E2E:

```bash
npx playwright test
```

---

## Future Enhancements

- Multiplayer SQL Competitions
- Real-time Collaboration
- AI Generated Challenges
- Interview Preparation Tracks
- Advanced Analytics

---

## Author

**Dhanush Annam**

GitHub:
https://github.com/AnnamDhanush14

---

## License

This project is intended for educational and learning purposes.

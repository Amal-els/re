---
name: repurpose-youtube-video
description: '**WORKFLOW SKILL** — Create AI-powered social media manager that repurposes YouTube videos into optimized posts for LinkedIn, Instagram, and X (Twitter). USE FOR: building web apps that extract YouTube content, generate platform-specific visuals with DALL-E, create tailored text with Claude, and automate publishing via n8n workflows. DO NOT USE FOR: general social media posting without YouTube integration; non-AI content generation; manual posting workflows.'
---

# Repurpose YouTube Video Skill

## Overview

This skill provides a complete workflow for building an AI social media manager that:

1. **Extracts content** from YouTube videos
2. **Generates platform-optimized visuals** using DALL-E
3. **Creates tailored text content** using Claude
4. **Automates publishing** via n8n workflows
5. **Maintains a database log** of published posts

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React
- **Database**: PostgreSQL
- **Automation**: n8n (self-hosted)
- **AI Services**: Claude (content), DALL-E (visuals)
- **Deployment**: Docker containers

## Key Components

### 1. Web Application Structure
```
social-media-poster/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── routes/
│   │   │   │   ├── youtube.py      # YouTube URL processing
│   │   │   │   ├── posts.py        # Post management
│   │   │   │   └── n8n.py          # n8n webhook integration
│   │   ├── core/
│   │   │   ├── config.py           # Settings & API keys
│   │   │   ├── database.py         # PostgreSQL connection
│   │   │   └── security.py         # API key validation
│   │   ├── models/
│   │   │   ├── post.py             # Post data models
│   │   │   └── user.py             # User/session models
│   │   └── services/
│   │       ├── youtube_extractor.py # YouTube API integration
│   │       ├── ai_content.py       # Claude integration
│   │       ├── visual_generator.py # DALL-E integration
│   │       └── n8n_client.py       # n8n workflow triggers
│   ├── requirements.txt
│   ├── Dockerfile
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── VideoInput.js       # YouTube URL input
│   │   │   ├── PostPreview.js      # Post preview cards
│   │   │   ├── PublishButton.js    # Manual publish controls
│   │   │   └── PostHistory.js      # Published posts log
│   │   ├── pages/
│   │   │   ├── Dashboard.js        # Main dashboard
│   │   │   └── Settings.js         # API key configuration
│   │   ├── services/
│   │   │   └── api.js              # Backend API calls
│   │   └── App.js
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── n8n-workflows/
│   ├── repurpose-workflow.json     # Main automation workflow
│   └── webhook-endpoints.json      # API endpoints
├── docker-compose.yml
├── .env.example
└── README.md
```

### 2. n8n Workflow Architecture

The n8n workflow handles:
- **Webhook trigger** from web app submission
- **YouTube data extraction** (title, description, transcript)
- **Content generation** with Claude (platform-specific text)
- **Visual creation** with DALL-E (optimized for each platform)
- **Post scheduling** and publishing to social platforms
- **Database logging** of published posts with live URLs

### 3. Database Schema

```sql
-- Posts table for tracking generated content
CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    youtube_url VARCHAR(500) NOT NULL,
    youtube_title VARCHAR(500),
    youtube_description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending' -- pending, approved, published, failed
);

-- Generated content for each platform
CREATE TABLE platform_posts (
    id SERIAL PRIMARY KEY,
    post_id INTEGER REFERENCES posts(id),
    platform VARCHAR(50) NOT NULL, -- linkedin, instagram, twitter
    content_text TEXT,
    visual_url VARCHAR(500),
    published_url VARCHAR(500),
    published_at TIMESTAMP,
    status VARCHAR(50) DEFAULT 'generated' -- generated, published, failed
);
```

## Implementation Steps

### Step 1: Environment Setup
1. Create `.env` file with API keys:
   - `ANTHROPIC_API_KEY` (for Claude)
   - `OPENAI_API_KEY` (for DALL-E)
   - `YOUTUBE_API_KEY` (for video data extraction)
   - `N8N_WEBHOOK_URL` (for workflow triggers)
   - `DATABASE_URL` (PostgreSQL connection)

2. Set up PostgreSQL database
3. Configure n8n instance with required credentials

### Step 2: Backend Development
1. Implement YouTube API integration for content extraction
2. Create Claude service for platform-specific content generation
3. Build DALL-E service for visual creation
4. Develop n8n webhook client for workflow triggering
5. Set up database models and CRUD operations

### Step 3: Frontend Development
1. Create React components for video URL input
2. Build post preview interface with platform-specific layouts
3. Implement manual approval/publish workflow
4. Add post history dashboard with live URL tracking

### Step 4: n8n Workflow Creation
1. Design workflow with webhook trigger
2. Add nodes for YouTube data extraction
3. Implement AI content generation nodes
4. Create visual generation and optimization steps
5. Add social media publishing nodes with error handling
6. Include database logging for published posts

### Step 5: Deployment
1. Containerize backend and frontend with Docker
2. Set up docker-compose for local development
3. Configure production deployment (optional)

## API Key Management

All API keys are stored securely in `.env` file:
- Never committed to version control
- Loaded via python-dotenv in backend
- Validated on application startup
- Accessible only to authorized backend services

## Security Considerations

- API keys never exposed to frontend
- All external API calls made server-side
- Input validation for YouTube URLs
- Rate limiting on n8n webhook endpoints
- Database connection pooling and prepared statements

## Usage Workflow

1. User enters YouTube URL in web interface
2. Backend extracts video metadata and transcript
3. n8n workflow generates platform-specific content
4. User reviews generated posts in preview interface
5. Manual approval triggers publishing to each platform
6. Published posts logged with live URLs for tracking

## Best Practices

- **Error Handling**: Comprehensive error handling in n8n workflows
- **Rate Limiting**: Respect API limits for all services
- **Content Optimization**: Platform-specific formatting and hashtags
- **Visual Standards**: Correct image dimensions for each platform
- **Logging**: Detailed logging of all operations for debugging
- **Testing**: Unit tests for backend services, integration tests for workflows
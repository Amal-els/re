# AI Social Media Poster

An AI-powered web application that repurposes YouTube videos into optimized social media posts for LinkedIn, Instagram, and X (Twitter) using n8n workflows.

## Features

- **YouTube Content Extraction**: Automatically extracts video titles, descriptions, and transcripts
- **AI Content Generation**: Uses OpenRouter models to create platform-specific text content
- **Visual Generation**: Uses Hugging Face image generation to create optimized images for each platform
- **Manual Review & Publish**: Review generated content before publishing
- **Database Logging**: Tracks all published posts with live URLs
- **n8n Integration**: Automated workflows for content processing and publishing

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React with Bootstrap
- **Database**: PostgreSQL
- **Automation**: n8n (self-hosted)
- **AI Services**: OpenRouter (content), Hugging Face (visuals)

## Quick Start

### Prerequisites

1. **API Keys**: Get API keys for:
  - [OpenRouter](https://openrouter.ai/)
  - [Hugging Face](https://huggingface.co/) (for image generation)
  - [X Developer App](https://developer.x.com/)
  - [Meta App](https://developers.facebook.com/) (for Instagram Business publishing)
  - [YouTube Data API](https://console.developers.google.com/)

2. **n8n**: Install n8n locally or use n8n Cloud

3. **PostgreSQL**: Install PostgreSQL or use Docker

### Installation

1. **Clone and setup**:
   ```bash
   git clone <repository-url>
   cd social-media-poster
   ```

2. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Using Docker (Recommended)**:
   ```bash
   docker-compose up --build
   ```

4. **Manual setup**:
   ```bash
   # Backend
   cd backend
   pip install -r requirements.txt
   uvicorn main:app --reload

   # Frontend (new terminal)
   cd frontend
   npm install
   npm start

   # n8n (new terminal)
   npx n8n
   ```

5. **Automatic local PostgreSQL setup (manual backend runs)**:
   ```bash
   python scripts/setup_postgres.py
   ```
   The script reads `DATABASE_URL` from `.env`, prompts for your local PostgreSQL admin password, creates the app user/database if needed, and initializes the tables.

### n8n Setup

1. Open n8n at http://localhost:5678
2. Import workflow from `n8n-workflows/repurpose-workflow.json`
3. Configure your social media API credentials in n8n
4. Update webhook URLs in the workflow

## Usage

1. **Enter YouTube URL**: Paste a YouTube video URL in the web interface
2. **Generate Content**: The system extracts video data and generates AI content
3. **Review Posts**: Preview the generated posts for each platform
4. **Publish Manually**: Click "Publish Now" for each platform you want to post to
5. **Track History**: View all published posts with live URLs in the history section

## API Endpoints

### YouTube Processing
- `POST /api/v1/youtube/extract` - Extract content and generate posts
- `POST /api/v1/youtube/publish/{post_id}/{platform}` - Publish to specific platform

### Posts Management
- `GET /api/v1/posts/posts` - Get all posts
- `GET /api/v1/posts/posts/{post_id}` - Get specific post
- `DELETE /api/v1/posts/posts/{post_id}` - Delete post

### n8n Integration
- `POST /api/v1/n8n/webhook` - Receive n8n webhooks
- `POST /api/v1/n8n/test-workflow` - Test n8n connection

## Database Schema

```sql
-- Main posts table
CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    youtube_url VARCHAR(500) NOT NULL,
    youtube_title VARCHAR(500),
    youtube_description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'pending'
);

-- Platform-specific posts
CREATE TABLE platform_posts (
    id SERIAL PRIMARY KEY,
    post_id INTEGER REFERENCES posts(id),
    platform VARCHAR(50) NOT NULL,
    content_text TEXT,
    visual_url VARCHAR(500),
    published_url VARCHAR(500),
    published_at TIMESTAMP,
    status VARCHAR(50) DEFAULT 'generated'
);
```

## Configuration

### Environment Variables

```env
# API Keys
OPENROUTER_API_KEY=your_openrouter_key
OPENROUTER_MODEL=openai/gpt-4o-mini
HUGGINGFACE_API_KEY=your_huggingface_key
HUGGINGFACE_IMAGE_MODEL=black-forest-labs/FLUX.1-Krea-dev
HUGGINGFACE_PROVIDER=
FRONTEND_BASE_URL=http://localhost:3000
X_CLIENT_ID=your_x_client_id
X_REDIRECT_URI=http://localhost:8000/api/v1/social/callback/twitter
INSTAGRAM_APP_ID=your_instagram_app_id
INSTAGRAM_APP_SECRET=your_instagram_app_secret
INSTAGRAM_REDIRECT_URI=http://localhost:8000/api/v1/social/callback/instagram
YOUTUBE_API_KEY=your_youtube_key
N8N_WEBHOOK_URL=http://localhost:5678/webhook/youtube-repurpose

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/social_media_poster

# Application
DEBUG=True
SECRET_KEY=your-secret-key
```

### n8n Credentials

Set up credentials in n8n for:
- LinkedIn API
- Instagram API
- Twitter API

## Development

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Quality

```bash
# Backend linting
cd backend
flake8
black .

# Frontend linting
cd frontend
npm run lint
```

## Deployment

### Production Setup

1. **Environment**: Set up production PostgreSQL database
2. **n8n**: Deploy n8n to production environment
3. **Backend**: Deploy FastAPI app (Railway, Heroku, etc.)
4. **Frontend**: Build and deploy React app (Vercel, Netlify, etc.)

### Docker Production

```bash
docker-compose -f docker-compose.prod.yml up --build
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
- Check the [Issues](https://github.com/your-repo/issues) page
- Review the [n8n Documentation](https://docs.n8n.io/)
- Check API documentation for [OpenRouter](https://openrouter.ai/docs) and [Hugging Face](https://huggingface.co/docs/api-inference/tasks/text-to-image)

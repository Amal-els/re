import React, { useEffect, useState } from 'react';
import { Container, Alert } from 'react-bootstrap';
import { useLocation, useNavigate } from 'react-router-dom';
import VideoInput from '../components/VideoInput';
import PostPreview from '../components/PostPreview';
import PostHistory from '../components/PostHistory';

const Dashboard = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [currentPost, setCurrentPost] = useState(null);
  const [successMessage, setSuccessMessage] = useState('');

  useEffect(() => {
    const params = new URLSearchParams(location.search);
    const platform = params.get('platform');
    if (!platform) {
      return;
    }

    if (params.get('published') === '1') {
      setSuccessMessage(`Successfully connected and published to ${platform}.`);
    } else if (params.get('connected') === '1') {
      setSuccessMessage(`Successfully connected your ${platform} account.`);
    }

    navigate('/', { replace: true });
  }, [location.search, navigate]);

  const handleContentExtracted = (postData) => {
    setCurrentPost(postData);
    setSuccessMessage('');
  };

  const handlePublish = (platform, result) => {
    if (result.status === 'manual_required') {
      setSuccessMessage(`Opened the X composer for ${platform}. Finish the post there.`);
      return;
    }

    setSuccessMessage(`Successfully published to ${platform}.`);
    if (currentPost) {
      setCurrentPost(prev => ({
        ...prev,
        generated_content: prev.generated_content.map(content =>
          content.platform === platform
            ? { ...content, status: 'published', published_url: result.published_url }
            : content
        )
      }));
    }
  };

  return (
    <Container fluid className="px-0">
      <section className="hero-panel">
        <div className="hero-copy">
          <span className="eyebrow">Content Operations</span>
          <h1>Turn one YouTube upload into polished social drafts in minutes.</h1>
          <p>
            Extract the video context, generate platform-specific copy, and move straight into
            review and publishing from one workspace.
          </p>
          <div className="hero-metrics">
            <div>
              <strong>3</strong>
              <span>channels prepared</span>
            </div>
            <div>
              <strong>1</strong>
              <span>review queue</span>
            </div>
            <div>
              <strong>Fast</strong>
              <span>draft generation</span>
            </div>
          </div>
        </div>
        <div className="hero-aside">
          <div className="hero-note">
            <span className="hero-note-label">Workflow</span>
            <p>Paste a YouTube URL, review AI-generated drafts, then connect accounts only when you are ready to publish.</p>
          </div>
        </div>
      </section>

      {successMessage && (
        <Alert variant="success" dismissible onClose={() => setSuccessMessage('')} className="app-alert">
          {successMessage}
        </Alert>
      )}

      <VideoInput onContentExtracted={handleContentExtracted} />

      {currentPost && (
        <section className="content-section">
          <div className="section-heading">
            <div>
              <span className="section-kicker">Generated Campaign</span>
              <h3>{currentPost.video_data.title}</h3>
            </div>
          </div>
          <PostPreview
            postData={currentPost}
            onPublish={handlePublish}
          />
        </section>
      )}

      <PostHistory />
    </Container>
  );
};

export default Dashboard;
